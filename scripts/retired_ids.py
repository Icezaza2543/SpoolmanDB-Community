"""Fail-closed retirement contracts; retired identities never require Git recovery."""

import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlparse

from scripts.duplicate_catalog import (
    check_reclassification, corrected_rename_identity, corrected_rename_pair, identity_from_key, rename_identity,
)

ENTRY_FIELDS = {"replaced_by", "reason", "ref", "source", "retired_key"}
# duplicate: merged into an existing historical record with the same physical identity.
# rename: same physical record under a new name; the replacement is a new ID that must
#         differ only by name text repeating the manufacturer or material.
# reclassification: same physical record under a more specific material code
#         (TPU -> TPU-85A, CF -> PA-CF); the replacement is a new ID whose name may
#         also drop the text the new code now carries.
REASONS = {"duplicate", "rename", "reclassification"}
# Reasons whose replacement is a new ID for the same physical record.
MIGRATION_REASONS = {"rename", "reclassification"}


def serialize_registry(registry):
    """Keep insertions local in the registry diff, preserving entry values."""
    ordered = {**registry, "retired": dict(sorted(registry["retired"].items()))}
    return json.dumps(ordered, indent=2, ensure_ascii=False) + "\n"


def prior_hop_matches(previous, intermediate, target, key):
    hop = previous.get(intermediate, {})
    return hop.get("reason") == "rename" and hop.get("retired_key") == key and hop.get("replaced_by") == target


def verified_correction_transition(correction_id, binding, target, retired, current_ids):
    """Return a reviewed correction's exact hop when it leads to ``target``."""
    if not isinstance(binding, dict) or not isinstance(binding.get("rename"), dict):
        return None
    rename = binding["rename"]
    correction_entry = retired.get(correction_id)
    if (correction_entry is None or correction_entry.get("reason") != "rename" or
            binding.get("key") != correction_entry.get("retired_key") or
            set(rename) != {"replaced_by", "new_key"} or
            not isinstance(rename.get("replaced_by"), str) or
            not isinstance(rename.get("new_key"), str) or target not in current_ids or
            correction_entry.get("replaced_by") not in
            (rename["replaced_by"], target)):
        return None

    intermediate = rename["replaced_by"]
    new_key = rename["new_key"]
    if intermediate == target:
        if current_ids.get(target) != new_key:
            return None
    else:
        next_entry = retired.get(intermediate)
        if (next_entry is None or next_entry.get("reason") != "rename" or
                next_entry.get("replaced_by") != target or
                next_entry.get("retired_key") != new_key):
            return None

    try:
        if not corrected_rename_pair(binding["key"], new_key, binding.get("correction")):
            return None
    except (ValueError, TypeError):
        return None
    return intermediate, new_key


def correction_chain_matches(stored_key, correction_id, binding, target,
                             retired, current_ids, previous_target, previous):
    """Match an alias to the exact reviewed correction hop and any ordinary rename after it."""
    transition = verified_correction_transition(
        correction_id, binding, target, retired, current_ids)
    if transition is None:
        return False
    intermediate, correction_key = transition
    if (previous_target not in (correction_id, intermediate, target)
            and not prior_hop_matches(previous, intermediate, previous_target, correction_key)):
        return False

    proof_keys = {
        binding["key"],
        correction_key,
        current_ids[target],
    }
    try:
        stored_identity = identity_from_key(stored_key)
        if any(stored_identity == identity_from_key(proof_key) for proof_key in proof_keys):
            return True
        for proof_key in proof_keys:
            try:
                if rename_identity(stored_key) == rename_identity(proof_key):
                    return True
            except ValueError:
                pass
        for proof_key in (correction_key, binding["key"]):
            if corrected_rename_pair(proof_key, correction_key, binding.get("correction")):
                return identity_from_key(stored_key) == identity_from_key(proof_key)
    except (ValueError, TypeError):
        pass
    return False


def valid_source(source):
    if not isinstance(source, str):
        return False
    parsed = urlparse(source)
    return bool(re.fullmatch(r"[0-9a-fA-F]{40}", source) or
                (parsed.scheme in ("http", "https") and parsed.hostname))


def load_contract(source, root, filename, section):
    """Missing files at an existing pre-contract commit mean an empty contract."""
    empty = {"version": 1, section: {}}
    if isinstance(source, dict):
        return source
    if source is None:
        source = Path(root) / "contracts" / filename
    if isinstance(source, Path) or Path(str(source)).is_file():
        path = Path(source)
        if not path.exists():
            return empty
        raw = path.read_text(encoding="utf-8")
    else:
        ref = str(source)
        subprocess.run(["git", "rev-parse", "--verify", f"{ref}^{{commit}}"], cwd=root, capture_output=True, check=True)
        rel = f"contracts/{filename}"
        listing = subprocess.run(["git", "ls-tree", ref, "--", rel], cwd=root, capture_output=True, text=True, check=True)
        if not listing.stdout.strip():
            return empty
        raw = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=root, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate contract key: {key}")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def registry_structure(payload):
    errors = []
    if not isinstance(payload, dict) or set(payload) != {"version", "retired"} or type(payload.get("version")) is not int or payload["version"] != 1 or not isinstance(payload.get("retired"), dict):
        return ["registry version/fields must be version 1 and a retired object"]
    for old_id, entry in payload["retired"].items():
        if not isinstance(old_id, str) or not old_id or not isinstance(entry, dict) or set(entry) != ENTRY_FIELDS or not all(isinstance(value, str) and value.strip() for value in entry.values()):
            errors.append(f"registry {old_id}: invalid entry fields")
            continue
        if entry["reason"] not in REASONS:
            errors.append(f"registry {old_id}: invalid reason")
        if not valid_source(entry["source"]):
            errors.append(f"registry {old_id}: invalid source (expected commit SHA or URL)")
        try:
            # Decomposition is separately checked with reviewed bindings.
            if len(entry["retired_key"].split("::")) != 9:
                raise ValueError("expected nine components")
        except ValueError as exc:
            errors.append(f"registry {old_id}: invalid retired_key: {exc}")
    return errors


def check_registry(head, base, base_manifest, current_manifest, head_manifest, audits=None):
    errors = registry_structure(head) + registry_structure(base)
    if errors:
        return errors, set(), set()
    retired, previous = head["retired"], base["retired"]
    current_ids = {value: key for key, value in current_manifest.items()}
    historical_ids = set(base_manifest.values())
    restored = set()
    audits = audits or {}
    trusted_keys = set(base_manifest) | set(current_manifest) | {
        entry["retired_key"] for entry in retired.values()
    }
    for identity, binding in audits.items():
        if (isinstance(binding, dict) and "parts" in binding and
                (not isinstance(binding.get("anchor_key"), str) or binding["anchor_key"] not in trusted_keys)):
            errors.append(f"registry {identity}: qualifier anchor must be an exact trusted identity key")
    for old_id, old_entry in previous.items():
        if old_id not in retired:
            exact_key = old_entry["retired_key"]
            if current_ids.get(old_id) != exact_key or head_manifest.get(exact_key) != old_id:
                errors.append(f"registry {old_id}: deletion requires exact reinstatement and baseline re-enrollment")
            else:
                restored.add(old_id)
            continue
        entry = retired[old_id]
        if any(entry[field] != old_entry[field] for field in ENTRY_FIELDS - {"replaced_by"}):
            errors.append(f"registry {old_id}: original evidence/retired_key fields are immutable")
        old_target = old_entry["replaced_by"]
        if entry["replaced_by"] != old_target:
            if old_target not in retired or old_target in previous or retired[old_target]["replaced_by"] != entry["replaced_by"]:
                errors.append(f"registry {old_id}: re-point only when the old target is newly retired to the same final target")
    for old_id, entry in retired.items():
        target = entry["replaced_by"]
        stored_key = entry["retired_key"]
        if old_id not in previous:
            if old_id not in historical_ids:
                errors.append(f"registry {old_id}: new retirement must refer to a historical ID")
            if base_manifest.get(stored_key) != old_id:
                errors.append(f"registry {old_id}: retired_key does not match trusted baseline")
        elif old_id in historical_ids and base_manifest.get(stored_key) != old_id:
            errors.append(f"registry {old_id}: stored key does not match trusted baseline")
        if old_id == target:
            errors.append(f"registry {old_id}: self-mapping forbidden")
        if target in retired:
            errors.append(f"registry {old_id}: chain/cycle forbidden")
        if target not in current_ids:
            errors.append(f"registry {old_id}: replacement must be a surviving compiled record")
        rename = entry["reason"] in MIGRATION_REASONS
        if old_id not in previous and not rename and target not in historical_ids:
            errors.append(f"registry {old_id}: replacement must be an existing historical record")
        if old_id not in previous and rename and target in historical_ids:
            errors.append(f"registry {old_id}: {entry['reason']} replacement must be a new ID; use reason duplicate to merge into an existing record")
        if old_id in current_ids:
            errors.append(f"registry {old_id}: retired ID must not reappear")
        if target in current_ids:
            try:
                if entry["reason"] == "reclassification":
                    check_reclassification(stored_key, current_ids[target])
                    old = new = None
                elif rename:
                    binding = audits.get(old_id)
                    reviewed = binding.get("rename") if isinstance(binding, dict) else None
                    if reviewed is not None:
                        if (binding.get("key") != stored_key or
                                verified_correction_transition(old_id, binding, target,
                                                               retired, current_ids) is None):
                            raise ValueError("reviewed correction mapping does not match the retired and replacement records")
                        if old_id in previous:
                            previous_target = previous[old_id]["replaced_by"]
                            if (previous_target in retired and reviewed["replaced_by"] != previous_target
                                    and not prior_hop_matches(previous, reviewed["replaced_by"], previous_target, reviewed["new_key"])):
                                raise ValueError("reviewed correction audit was rewritten instead of preserved")
                        old, new = None, None
                    else:
                        matched = False
                        try:
                            old, new = rename_identity(stored_key), rename_identity(current_ids[target])
                            matched = old == new
                        except ValueError:
                            pass
                        if not matched:
                            previous_target = previous.get(old_id, {}).get("replaced_by")
                            for correction_id, correction_binding in audits.items():
                                if correction_chain_matches(
                                        stored_key, correction_id, correction_binding,
                                        target, retired, current_ids, previous_target, previous):
                                    old, new = None, None
                                    matched = True
                                    break
                        if not matched:
                            raise ValueError("physical color/line or package identity differs")
                else:
                    old = identity_from_key(stored_key, audits.get(old_id))
                    verified_correction = False
                    previous_target = previous.get(old_id, {}).get("replaced_by")
                    for correction_id, binding in audits.items():
                        if correction_chain_matches(
                                stored_key, correction_id, binding,
                                target, retired, current_ids, previous_target, previous):
                            verified_correction = True
                            break
                    if verified_correction:
                        old, new = None, None
                    else:
                        new = identity_from_key(current_ids[target], audits.get(target))
                if old != new:
                    raise ValueError("physical color/line or package identity differs")
            except (ValueError, TypeError) as exc:
                errors.append(f"registry {old_id}: identity mismatch: {exc}")
    return errors, set(retired) if not errors else set(), restored if not errors else set()


def reviewed_bindings(payload, root):
    """Local tracked review references carry the approved correction and per-ID bindings."""
    bindings = {}
    for entry in payload.get("retired", {}).values():
        ref = entry.get("ref", "") if isinstance(entry, dict) else ""
        if not isinstance(ref, str) or not ref.endswith(".json"):
            continue
        path = (Path(root) / ref).resolve()
        if not path.is_relative_to(Path(root).resolve()):
            raise ValueError("review reference escapes repository")
        if not path.is_file():
            raise ValueError(f"referenced review audit must exist: {ref}")
        review = load_contract(path, root, path.name, "bindings")
        if not isinstance(review, dict):
            raise ValueError("review audit must be an object")
        correction = review.get("correction")
        if correction is not None:
            if (review.get("version") != 1 or not isinstance(correction, dict) or
                    set(correction) != {"manufacturer", "file", "spelling"}):
                raise ValueError("review audit correction must contain manufacturer, file and spelling")
        if not isinstance(review.get("bindings"), dict):
            raise ValueError(f"review {ref} requires identity bindings")
        for identity, binding in review["bindings"].items():
            if not isinstance(binding, dict):
                raise ValueError(f"reviewed binding {identity} must be an object")
            if correction is not None:
                binding = {**binding, "correction": correction}
            if identity in bindings and bindings[identity] != binding:
                raise ValueError(f"conflicting reviewed bindings for {identity}")
            bindings[identity] = binding
    return bindings
