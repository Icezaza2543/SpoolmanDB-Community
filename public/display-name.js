(function (global) {
    "use strict";

    function escapeRegExp(value) {
        return String(value).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    }

    function materialAppearsInName(name, material) {
        if (!name || !material) {
            return false;
        }

        const pattern = new RegExp(
            "(?<![A-Z0-9])" + escapeRegExp(String(material).toUpperCase()) + "(?![A-Z0-9])"
        );
        return pattern.test(String(name).toUpperCase());
    }

    function getDisplayName(item) {
        const name = item && item.name ? String(item.name) : "";
        const material = item && item.material ? String(item.material) : "";

        if (!name) {
            return name;
        }

        if (!material || materialAppearsInName(name, material)) {
            return name;
        }

        return material + " " + name;
    }

    function getSpoolValue(item) {
        if (!item) {
            return "none";
        }
        if (item.is_refill === true) {
            return "refill";
        }

        const spoolType = item.spool_type && String(item.spool_type).toLowerCase();
        if (!spoolType || ["null", "none", "unknow", "unknown"].includes(spoolType)) {
            return "none";
        }
        return spoolType;
    }

    function swatchAlpha(item) {
        const colors = item.color_hex ? [item.color_hex] : (item.color_hexes || []);
        if (!colors.length) return "No swatch";
        return colors.map((hex) => {
            if (!/^[0-9a-f]{8}$/i.test(hex)) return "Not supplied";
            return Math.round(parseInt(hex.slice(6), 16) * 100 / 255) + "%";
        }).join(" / ");
    }

    function buildFilamentSearchText(item) {
        if (!item) {
            return "";
        }
        const spoolValue = getSpoolValue(item);

        return [
            item.id,
            item.manufacturer,
            item.manufacturer === "NTH Grillon" ? "NTH " + String(item.name || "").replace(/^grillon3\b/i, "Grilon3") : null,
            item.translucent === true ? "translucent" : null,
            item.fill,
            item.name,
            getDisplayName(item),
            item.material,
            spoolValue === "none" ? null : spoolValue,
            item.color_hex,
            ...(Array.isArray(item.color_hexes) ? item.color_hexes : []),
            ...(Array.isArray(item.codes) ? item.codes : []),
            ...(Array.isArray(item.eans) ? item.eans : []),
            ...(Array.isArray(item.eans_refill) ? item.eans_refill : []),
        ]
            .filter(Boolean)
            .join(" ")
            .toLowerCase();
    }

    const api = {
        materialAppearsInName,
        getDisplayName,
        getSpoolValue,
        swatchAlpha,
        buildFilamentSearchText,
    };

    global.SpoolmanDisplayName = api;

    if (typeof module !== "undefined" && module.exports) {
        module.exports = api;
    }
})(typeof globalThis !== "undefined" ? globalThis : this);
