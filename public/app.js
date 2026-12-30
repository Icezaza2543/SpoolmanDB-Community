(function () {
    "use strict";

    const EXTERNAL_DB_URL = "https://icezaza2543.github.io/SpoolmanDB-Community/";
    const MAX_RENDERED_ROWS = 24;
    const searchCache = new WeakMap();
    const numberFormat = new Intl.NumberFormat("en-US");
    const MAX_QUALITY_ROWS = 140;
    const GITHUB_REPO = "https://github.com/Icezaza2543/SpoolmanDB-Community";
    const SOURCE_FINDER_LIMIT = 8;
    const SERVED_FROM_PUBLIC_DIR = window.location.pathname.split("/").includes("public");
    const resourcePath = (file) => SERVED_FROM_PUBLIC_DIR ? "../" + file : file;
    const displayNameApi = window.SpoolmanDisplayName || {
        getDisplayName: function (item) {
            return item && item.name ? item.name : "";
        },
        buildFilamentSearchText: function (item) {
            return item && item.name ? String(item.name).toLowerCase() : "";
        },
        getSpoolValue: function (item) {
            if (item && item.is_refill === true) return "refill";
            const spoolType = item && item.spool_type && String(item.spool_type).toLowerCase();
            if (!spoolType || ["null", "none", "unknow", "unknown"].includes(spoolType)) return "none";
            return spoolType;
        },
    };

    const SCHEMA_CONFIG = {
        filament: {
            title: "Filament source schema",
            file: "filaments.schema.json",
            paths: [resourcePath("filaments.schema.json")],
        },
        compiledFilament: {
            title: "Compiled filament schema",
            file: "filaments.compiled.schema.json",
            paths: [resourcePath("filaments.compiled.schema.json")],
        },
        material: {
            title: "Material defaults schema",
            file: "materials.schema.json",
            paths: [resourcePath("materials.schema.json")],
        },
    };

    const state = {
        filaments: [],
        ids: new Set(),
        retired: null,
        registryStatus: "idle",
        materials: [],
        matches: [],
        manufacturerCounts: new Map(),
        qualityIssues: [],
        qualityMetrics: null,
        schemas: {},
        schemaPaths: {},
        schemaErrors: {},
        homeCharts: [],
        dashboardMetrics: null,
        homeInitialized: false,
        catalogPage: 0,
        catalogView: "cards",
    };

    const elements = {
        loadStatus: document.querySelector("#load-status"),
        statFilaments: document.querySelector("#stat-filaments"),
        statManufacturers: document.querySelector("#stat-manufacturers"),
        statMaterials: document.querySelector("#stat-materials"),
        statMulticolor: document.querySelector("#stat-multicolor"),
        statProductIds: document.querySelector("#stat-product-ids"),
        statDocuments: document.querySelector("#stat-documents"),
        filters: document.querySelector("#filters"),
        search: document.querySelector("#search"),
        material: document.querySelector("#material-filter"),
        manufacturer: document.querySelector("#manufacturer-filter"),
        diameter: document.querySelector("#diameter-filter"),
        spool: document.querySelector("#spool-filter"),
        missingTare: document.querySelector("#tare-filter"),
        resultsSummary: document.querySelector("#results-summary"),
        activeFilters: document.querySelector("#active-filters"),
        resultsBody: document.querySelector("#results-body"),
        qualitySummary: document.querySelector("#quality-summary"),
        qualityFilter: document.querySelector("#quality-filter"),
        qualityMeta: document.querySelector("#quality-meta"),
        qualityIssuesBody: document.querySelector("#quality-issues-body"),
        schemaChoice: document.querySelector("#schema-choice"),
        schemaStatus: document.querySelector("#schema-status"),
        schemaSummary: document.querySelector("#schema-summary"),
        schemaFieldsBody: document.querySelector("#schema-fields-body"),
        schemaOpenLink: document.querySelector("#schema-open-link"),
        schemaCopyUrl: document.querySelector("#schema-copy-url"),
        contributorSourceInput: document.querySelector("#contributor-source-input"),
        contributorSourceResults: document.querySelector("#contributor-source-results"),
        navLinks: document.querySelectorAll(".nav-link"),
        heroSection: document.querySelector(".hero"),
        statsGrid: document.querySelector(".stats-grid"),
        homeSection: document.querySelector("#home"),
        analyticsSection: document.querySelector("#analytics"),
        explorerSection: document.querySelector("#explorer"),
        qualitySection: document.querySelector("#quality"),
        schemaSection: document.querySelector("#schema"),
        contributeSection: document.querySelector("#contribute"),
        chartKnowledge: document.querySelector("#knowledge-graph-chart"),
        chartMaterial: document.querySelector("#material-composition-chart"),
        chartManufacturer: document.querySelector("#top-manufacturers-chart"),
        chartSpool: document.querySelector("#spool-type-chart"),
        chartCoverage: document.querySelector("#database-coverage-chart"),
        chartColor: document.querySelector("#color-spectrum-chart"),
        dbSchemaSection: document.querySelector("#db-schema"),
    };

    document.addEventListener("DOMContentLoaded", init);

    function handleRouting() {
        const hash = (window.location.hash || "#home").split("?")[0];
        const validHashes = ["#home", "#analytics", "#explorer", "#schema", "#contribute"];
        const activeHash = validHashes.includes(hash) ? hash : "#home";

        const sections = {
            "#home": elements.homeSection,
            "#analytics": elements.analyticsSection,
            "#explorer": elements.explorerSection,
            "#schema": elements.schemaSection,
            "#contribute": elements.contributeSection
        };

        Object.entries(sections).forEach(([id, sectionEl]) => {
            if (sectionEl) {
                sectionEl.style.display = activeHash === id ? "" : "none";
            }
        });

        elements.navLinks.forEach((link) => {
            const linkHash = link.getAttribute("href");
            if (linkHash === activeHash) {
                link.classList.add("active");
                link.setAttribute("aria-current", "page");
            } else {
                link.classList.remove("active");
                link.removeAttribute("aria-current");
            }
        });

        if (activeHash === "#explorer" && state.filaments.length) {
            restoreCatalogFilters();
            renderFilteredResults(false);
        } else if (activeHash === "#analytics") {
            if (!state.homeInitialized) {
                if (state.filaments.length > 0) {
                    initHomeDashboard();
                }
            } else {
                resizeHomeCharts();
            }
        } else if (activeHash === "#schema") {
            window.setTimeout(updateSchemaLines, 50);
        }

        const route = window.location.hash;
        const panel = route === "#home?view=brands" ? ".coverage-breakdown"
            : route === "#home?view=reviews" ? "#donkie-review" : null;
        if (panel) {
            document.querySelector(panel).open = true;
            if (panel === "#donkie-review") document.querySelector(".coverage-breakdown").open = false;
        }
        function positionPage() {
            if (window.location.hash !== route) return;
            if (panel) document.querySelector(".tare-summary").scrollIntoView();
            else window.scrollTo(0, 0);
        }
        positionPage();
        window.setTimeout(positionPage, 50);
    }

    async function init() {
        // Match download links to the same source paths used by the data loader.
        for (const link of document.querySelectorAll('a[href="filaments.json"], a[href="materials.json"]')) {
            link.setAttribute("href", resourcePath(link.getAttribute("href")));
        }
        window.addEventListener("hashchange", handleRouting);
        
        let resizeTimeout;
        window.addEventListener("resize", function () {
            clearTimeout(resizeTimeout);
            resizeTimeout = setTimeout(function () {
                if (window.location.hash === "#analytics") {
                    resizeHomeCharts();
                } else if (window.location.hash === "#schema") {
                    updateSchemaLines();
                }
            }, 100);
        });

        document.querySelector("#registry-link").href = SERVED_FROM_PUBLIC_DIR
            ? "../contracts/retired_ids.json" : "retired_ids.json";
        bindCopyButtons();
        bindQualityDashboard();
        bindSchemaViewer();
        bindContributorHelper();
        bindSchemaInteractions();
        let searchTimer;
        elements.filters.addEventListener("submit", event => event.preventDefault());
        elements.filters.addEventListener("input", function (event) {
            clearTimeout(searchTimer);
            state.catalogPage = 0;
            if (event.target === elements.search) searchTimer = setTimeout(renderFilteredResults, 150);
            else renderFilteredResults();
        });
        elements.filters.addEventListener("reset", function () {
            clearTimeout(searchTimer);
            state.catalogPage = 0;
            window.setTimeout(renderFilteredResults, 0);
        });
        bindCatalogControls();
        loadDonkieSummary();

        // Initial route handling
        handleRouting();

        try {
            const [filaments, materials] = await Promise.all([
                fetchJson([resourcePath("filaments.json")]),
                fetchJson([resourcePath("materials.json")]),
            ]);

            state.filaments = Array.isArray(filaments) ? filaments : [];
            state.ids = new Set(state.filaments.map(item => item.id));
            state.materials = Array.isArray(materials) ? materials : [];

            populateFilters();
            renderStats();
            renderFilteredResults(false);
            buildManufacturerIndex();
            renderContributorSourceFinder();
            computeAndRenderQuality();
            loadSchemas();

            buildDashboardMetrics();
            handleRouting();

            setStatus("Loaded " + formatNumber(state.filaments.length) + " filament variants.");
        } catch (error) {
            setStatus("Could not load JSON data. Serve this page through GitHub Pages or a local web server.", true);
            elements.resultsBody.replaceChildren(emptyRow("Data failed to load: " + error.message));
            document.querySelector("#catalog-cards").textContent = "The catalog could not load. Check your connection and reload this page.";
            elements.resultsSummary.textContent = "Catalog unavailable";
            document.querySelector("#tare-coverage").textContent = "Catalog coverage unavailable.";
            renderQualityError("Data failed to load: " + error.message);
            renderContributorSourceFinder("Data not loaded. Serve this page through GitHub Pages or a local web server.");
            loadSchemas();
        }
    }

    function hexToHsl(hex) {
        if (!hex || hex.length < 6) return { h: 0, s: 0, l: 0 };
        const r = parseInt(hex.substring(0, 2), 16) / 255;
        const g = parseInt(hex.substring(2, 4), 16) / 255;
        const b = parseInt(hex.substring(4, 6), 16) / 255;
        const max = Math.max(r, g, b), min = Math.min(r, g, b);
        let h, s, l = (max + min) / 2;
        if (max === min) {
            h = s = 0;
        } else {
            const d = max - min;
            s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
            switch (max) {
                case r: h = (g - b) / d + (g < b ? 6 : 0); break;
                case g: h = (b - r) / d + 2; break;
                case b: h = (r - g) / d + 4; break;
            }
            h /= 6;
        }
        return {
            h: Math.round(h * 360),
            s: Math.round(s * 100),
            l: Math.round(l * 100)
        };
    }

    function getColorFamily(h, s, l) {
        if (l < 15) return "Black";
        if (l > 85) return "White";
        if (s < 10) return "Grey";
        if (h >= 345 || h < 15) return "Red";
        if (h >= 15 && h < 45) {
            return l < 45 ? "Brown" : "Orange";
        }
        if (h >= 45 && h < 75) return "Yellow";
        if (h >= 75 && h < 165) return "Green";
        if (h >= 165 && h < 255) return "Blue";
        if (h >= 255 && h < 315) return "Purple";
        return "Pink";
    }

    function normalizeSpoolType(item) {
        const type = spoolValue(item);
        if (type === "none") return "Unknown";
        return type.charAt(0).toUpperCase() + type.slice(1);
    }

    function buildDashboardMetrics() {
        if (state.dashboardMetrics) return;

        const materialMap = new Map();
        const mfgMap = new Map();
        const spoolMap = new Map();
        const colorMap = new Map();
        const coverage = {
            color: 0,
            spoolType: 0,
            temp: 0,
            productIds: 0,
            documents: 0,
            origin: 0,
            density: 0,
            multicolor: 0
        };

        state.filaments.forEach((item) => {
            if (item.color_hex || (Array.isArray(item.color_hexes) && item.color_hexes.length > 0)) {
                coverage.color++;
            }
            if (spoolValue(item) !== "none") {
                coverage.spoolType++;
            }
            if (item.extruder_temp || (Array.isArray(item.extruder_temp_range) && item.extruder_temp_range.length > 0) ||
                item.bed_temp || (Array.isArray(item.bed_temp_range) && item.bed_temp_range.length > 0)) {
                coverage.temp++;
            }
            if (hasProductIds(item)) {
                coverage.productIds++;
            }
            if (hasDocuments(item)) {
                coverage.documents++;
            }
            if (item.country_of_origin) {
                coverage.origin++;
            }
            if (typeof item.density === "number" && item.density > 0) {
                coverage.density++;
            }
            if (Array.isArray(item.color_hexes) && item.color_hexes.length > 0) {
                coverage.multicolor++;
            }
            const mat = item.material || "Unknown";
            materialMap.set(mat, (materialMap.get(mat) || 0) + 1);

            const mfg = item.manufacturer || "Unknown";
            mfgMap.set(mfg, (mfgMap.get(mfg) || 0) + 1);

            const spool = normalizeSpoolType(item);
            spoolMap.set(spool, (spoolMap.get(spool) || 0) + 1);

            const hexes = item.color_hex ? [item.color_hex] : (item.color_hexes || []);
            hexes.forEach((hex) => {
                const hexClean = String(hex).toUpperCase();
                if (!isHex(hexClean)) return;
                
                let p = colorMap.get(hexClean);
                if (!p) {
                    const hsl = hexToHsl(hexClean);
                    p = {
                        hex: hexClean,
                        h: hsl.h,
                        s: hsl.s,
                        l: hsl.l,
                        count: 0,
                        brands: new Set(),
                        materials: new Set()
                    };
                    colorMap.set(hexClean, p);
                }
                p.count++;
                if (mfg) p.brands.add(mfg);
                if (mat) p.materials.add(mat);
            });
        });

        const colorPoints = Array.from(colorMap.values()).map(p => ({
            hex: p.hex,
            h: p.h,
            s: p.s,
            l: p.l,
            count: p.count,
            brandsCount: p.brands.size,
            brands: Array.from(p.brands),
            materials: Array.from(p.materials)
        }));

        const sortedMfg = Array.from(mfgMap.entries()).sort((a, b) => b[1] - a[1]);

        const nodes = [];
        const edges = new Set();
        const nodeMap = new Map();

        const addNode = (id, name, val, category) => {
            if (!nodeMap.has(id)) {
                nodeMap.set(id, nodes.length);
                nodes.push({
                    id,
                    name,
                    value: val,
                    symbolSize: val,
                    category
                });
            } else {
                nodes[nodeMap.get(id)].value += val;
            }
        };

        const top25Mfg = sortedMfg.slice(0, 25);
        if (top25Mfg.length > 0) {
            const maxVal = top25Mfg[0][1];
            top25Mfg.forEach(([name, count]) => {
                const size = Math.round(15 + (count / maxVal) * 35);
                addNode("mfg_" + name, name, size, 0);
            });
        }

        const sortedMat = Array.from(materialMap.entries()).sort((a, b) => b[1] - a[1]);
        const topMaterials = sortedMat.slice(0, 10);
        if (topMaterials.length > 0) {
            const maxVal = topMaterials[0][1];
            topMaterials.forEach(([name, count]) => {
                const size = Math.round(12 + (count / maxVal) * 28);
                addNode("mat_" + name, name, size, 1);
            });
        }

        const colorFamilies = ["Red", "Orange", "Yellow", "Green", "Blue", "Purple", "Pink", "Brown", "Black", "White", "Grey", "Clear"];
        colorFamilies.forEach((name) => {
            addNode("col_" + name, name, 18, 2);
        });

        const spoolTypes = ["Plastic", "Cardboard", "Metal", "Refill", "Unknown", "Other"];
        spoolTypes.forEach((name) => {
            addNode("spl_" + name, name, 15, 3);
        });

        const knownSpools = new Set(["Plastic", "Cardboard", "Metal", "Refill", "Unknown"]);

        state.filaments.forEach((item) => {
            const mfg = item.manufacturer || "Unknown";
            const mat = item.material || "Unknown";
            const spool = normalizeSpoolType(item);
            const safeSpool = knownSpools.has(spool) ? spool : "Other";

            if (top25Mfg.some(e => e[0] === mfg) && topMaterials.some(e => e[0] === mat)) {
                edges.add("mfg_" + mfg + "->mat_" + mat);
                edges.add("mat_" + mat + "->spl_" + safeSpool);

                const hexes = item.color_hex ? [item.color_hex] : (item.color_hexes || []);
                hexes.forEach((hex) => {
                    const hexClean = String(hex).toUpperCase();
                    if (!isHex(hexClean)) return;
                    const hsl = hexToHsl(hexClean);
                    const family = getColorFamily(hsl.h, hsl.s, hsl.l);
                    edges.add("mat_" + mat + "->col_" + family);
                });
            }
        });

        const graphLinks = Array.from(edges).map((linkStr) => {
            const [source, target] = linkStr.split("->");
            return { source, target };
        });

        state.dashboardMetrics = {
            totalFilaments: state.filaments.length,
            coverage: coverage,
            materials: sortedMat,
            manufacturers: sortedMfg,
            spools: Array.from(spoolMap.entries()).sort((a, b) => b[1] - a[1]),
            colorPoints,
            graph: {
                nodes,
                links: graphLinks
            }
        };
    }

    function renderKnowledgeGraphChart(chart, metrics) {
        const option = {
            backgroundColor: "transparent",
            tooltip: {
                renderMode: "richText",
                trigger: "item",
                formatter: function (params) {
                    if (params.dataType === "node") {
                        const catLabels = ["Manufacturer", "Material", "Color Family", "Packaging"];
                        return `${params.name}\nType: ${catLabels[params.data.category]}`;
                    }
                    return `Connection: ${params.data.source.replace(/^\w+_/, "")} → ${params.data.target.replace(/^\w+_/, "")}`;
                },
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            legend: [{
                data: ["Manufacturers", "Materials", "Color Families", "Packaging"],
                textStyle: { color: "#a1a1aa" },
                bottom: 10
            }],
            series: [{
                type: "graph",
                layout: "force",
                data: metrics.graph.nodes,
                links: metrics.graph.links,
                categories: [
                    { name: "Manufacturers", itemStyle: { color: "#f59e0b" } },
                    { name: "Materials", itemStyle: { color: "#06b6d4" } },
                    { name: "Color Families", itemStyle: { color: "#f43f5e" } },
                    { name: "Packaging", itemStyle: { color: "#10b981" } }
                ],
                roam: true,
                label: {
                    show: true,
                    position: "right",
                    formatter: function(params) {
                        return params.name.replace(/^\w+_/, "");
                    },
                    color: "#d9d9e3",
                    fontSize: 10,
                    minMargin: 5
                },
                force: {
                    repulsion: 150,
                    gravity: 0.1,
                    edgeLength: 70,
                    layoutAnimation: true
                },
                lineStyle: {
                    color: "rgba(245, 158, 11, 0.15)",
                    width: 1,
                    curveness: 0.1
                },
                emphasis: {
                    focus: "adjacency",
                    lineStyle: {
                        width: 3,
                        color: "rgba(245, 158, 11, 0.6)"
                    }
                }
            }]
        };
        chart.setOption(option);
    }

    function renderMaterialCompositionChart(chart, metrics) {
        const sortedData = metrics.materials;
        const mainData = [];
        let otherSum = 0;
        sortedData.forEach(([name, count], index) => {
            if (index < 7) {
                mainData.push({ name, value: count });
            } else {
                otherSum += count;
            }
        });
        if (otherSum > 0) {
            mainData.push({ name: "Other", value: otherSum });
        }

        const option = {
            backgroundColor: "transparent",
            color: ["#f59e0b", "#f97316", "#06b6d4", "#10b981", "#8b5cf6", "#ec4899", "#3b82f6", "#6b7280"],
            tooltip: {
                renderMode: "richText",
                trigger: "item",
                formatter: "{b}: {c} ({d}%)",
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            series: [{
                name: "Materials",
                type: "pie",
                radius: ["40%", "70%"],
                avoidLabelOverlap: true,
                itemStyle: {
                    borderRadius: 8,
                    borderColor: "#18181b",
                    borderWidth: 2
                },
                label: {
                    show: true,
                    color: "#d9d9e3",
                    fontSize: 11
                },
                labelLine: {
                    lineStyle: { color: "rgba(245, 158, 11, 0.3)" }
                },
                data: mainData
            }]
        };
        chart.setOption(option);
    }

    function renderTopManufacturersChart(chart, metrics) {
        const topData = metrics.manufacturers.slice(0, 12).reverse();
        const yAxisData = topData.map(e => e[0]);
        const seriesData = topData.map(e => e[1]);

        const option = {
            backgroundColor: "transparent",
            tooltip: {
                renderMode: "richText",
                trigger: "axis",
                axisPointer: { type: "shadow" },
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            grid: {
                left: "3%",
                right: "4%",
                bottom: "3%",
                top: "3%",
                containLabel: true
            },
            xAxis: {
                type: "value",
                splitLine: { lineStyle: { color: "rgba(245, 158, 11, 0.08)" } },
                axisLabel: { color: "#a1a1aa" }
            },
            yAxis: {
                type: "category",
                data: yAxisData,
                axisLabel: { color: "#d9d9e3", fontSize: 11 }
            },
            series: [{
                name: "Variants",
                type: "bar",
                data: seriesData,
                itemStyle: {
                    color: {
                        type: "linear",
                        x: 0, y: 0, x2: 1, y2: 0,
                        colorStops: [
                            { offset: 0, color: "rgba(249, 115, 22, 0.1)" },
                            { offset: 1, color: "#f59e0b" }
                        ]
                    },
                    borderRadius: [0, 4, 4, 0]
                }
            }]
        };
        chart.setOption(option);
    }

    function renderSpoolTypeChart(chart, metrics) {
        const data = metrics.spools.map(([name, count]) => ({ name, value: count }));

        const option = {
            backgroundColor: "transparent",
            color: ["#f59e0b", "#f97316", "#06b6d4", "#10b981", "#6b7280"],
            tooltip: {
                renderMode: "richText",
                trigger: "item",
                formatter: "{b}: {c} ({d}%)",
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            series: [{
                name: "Spool Material",
                type: "pie",
                radius: ["0%", "65%"],
                avoidLabelOverlap: true,
                itemStyle: {
                    borderRadius: 6,
                    borderColor: "#18181b",
                    borderWidth: 2
                },
                label: {
                    show: true,
                    color: "#d9d9e3",
                    fontSize: 11
                },
                labelLine: {
                    lineStyle: { color: "rgba(245, 158, 11, 0.3)" }
                },
                data: data
            }]
        };
        chart.setOption(option);
    }

    function renderColorSpectrumChart(chart, metrics) {
        const data = metrics.colorPoints.map(p => {
            const hex = "#" + p.hex;
            return {
                value: [
                    p.h,
                    p.l,
                    hex,
                    p.count,
                    p.brandsCount,
                    p.brands.join(", "),
                    p.materials.join(", ")
                ],
                itemStyle: {
                    color: hex
                }
            };
        });

        const option = {
            backgroundColor: "transparent",
            tooltip: {
                renderMode: "richText",
                trigger: "item",
                formatter: function (params) {
                    const val = params.value;
                    const brandsText = val[5] || "Unknown";
                    const materialsText = val[6] || "Unknown";
                    return `Hex: ${val[2]}\n` +
                           `Occurrences: ${val[3]}\n` +
                           `Brands (${val[4]}): ${brandsText}\n` +
                           `Materials: ${materialsText}`;
                },
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            xAxis: {
                type: "value",
                min: 0,
                max: 360,
                interval: 60,
                splitLine: { show: false },
                axisLabel: {
                    hideOverlap: false,
                    formatter: function (value) {
                        if (value === 0 || value === 360) return "Red";
                        if (value === 60) return "Yellow";
                        if (value === 120) return "Green";
                        if (value === 180) return "Cyan";
                        if (value === 240) return "Blue";
                        if (value === 300) return "Magenta";
                        return "";
                    },
                    color: "#a1a1aa"
                }
            },
            yAxis: {
                type: "value",
                min: 0,
                max: 100,
                splitLine: { lineStyle: { color: "rgba(245, 158, 11, 0.08)" } },
                name: "Lightness",
                nameTextStyle: { color: "#a1a1aa" },
                axisLabel: { color: "#a1a1aa" }
            },
            series: [{
                type: "scatter",
                data: data,
                symbolSize: 8,
                large: false,
                progressive: 500,
                progressiveThreshold: 2000,
                itemStyle: {
                    borderColor: "rgba(255, 255, 255, 0.2)",
                    borderWidth: 1
                }
            }]
        };
        chart.setOption(option);
    }

    function renderDatabaseCoverageChart(chart, metrics) {
        const total = metrics.totalFilaments;
        const categories = [
            "Color Data",
            "Packaging",
            "Temperature Data",
            "Product IDs",
            "TDS / SDS",
            "Country of Origin",
            "Density",
            "Multi-Color"
        ];
        const seriesData = [
            metrics.coverage.color,
            metrics.coverage.spoolType,
            metrics.coverage.temp,
            metrics.coverage.productIds,
            metrics.coverage.documents,
            metrics.coverage.origin,
            metrics.coverage.density,
            metrics.coverage.multicolor
        ].map(count => total ? Math.round((count / total) * 100) : 0);

        const option = {
            backgroundColor: "transparent",
            tooltip: {
                renderMode: "richText",
                trigger: "axis",
                axisPointer: { type: "shadow" },
                formatter: function (params) {
                    const idx = params[0].dataIndex;
                    const val = params[0].value;
                    const counts = [
                        metrics.coverage.color,
                        metrics.coverage.spoolType,
                        metrics.coverage.temp,
                        metrics.coverage.productIds,
                        metrics.coverage.documents,
                        metrics.coverage.origin,
                        metrics.coverage.density,
                        metrics.coverage.multicolor
                    ];
                    const reversedCounts = counts.slice().reverse();
                    return `${params[0].name}\n` +
                           `Coverage: ${val}% (${reversedCounts[idx]} / ${total} variants)`;
                },
                backgroundColor: "rgba(24, 24, 28, 0.95)",
                borderColor: "rgba(245, 158, 11, 0.3)",
                textStyle: { color: "#f4f4f5" }
            },
            grid: {
                left: "3%",
                right: "10%",
                bottom: "3%",
                top: "3%",
                containLabel: true
            },
            xAxis: {
                type: "value",
                min: 0,
                max: 100,
                axisLabel: { 
                    formatter: "{value}%",
                    color: "#a1a1aa"
                },
                splitLine: { lineStyle: { color: "rgba(245, 158, 11, 0.08)" } }
            },
            yAxis: {
                type: "category",
                data: categories.slice().reverse(),
                axisLabel: { color: "#d9d9e3", fontSize: 11 }
            },
            series: [{
                name: "Coverage",
                type: "bar",
                data: seriesData.slice().reverse(),
                itemStyle: {
                    color: {
                        type: "linear",
                        x: 0, y: 0, x2: 1, y2: 0,
                        colorStops: [
                            { offset: 0, color: "rgba(249, 115, 22, 0.1)" },
                            { offset: 1, color: "#f97316" }
                        ]
                    },
                    borderRadius: [0, 4, 4, 0]
                },
                label: {
                    show: true,
                    position: "right",
                    formatter: "{c}%",
                    color: "#d9d9e3",
                    fontSize: 10
                }
            }]
        };
        chart.setOption(option);
    }

    function initHomeDashboard() {
        if (state.homeInitialized) return;
        if (typeof echarts === "undefined") {
            console.error("Apache ECharts library is not loaded.");
            document.querySelectorAll(".echart-panel").forEach((panel) => {
                panel.style.display = "flex";
                panel.style.alignItems = "center";
                panel.style.justifyContent = "center";
                panel.style.color = "var(--muted)";
                panel.style.fontSize = "14px";
                panel.style.fontStyle = "italic";
                panel.textContent = "Visualization could not be loaded.";
            });
            return;
        }
        if (!state.dashboardMetrics) buildDashboardMetrics();

        if (elements.chartKnowledge) {
            const chart = echarts.init(elements.chartKnowledge);
            renderKnowledgeGraphChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }
        if (elements.chartMaterial) {
            const chart = echarts.init(elements.chartMaterial);
            renderMaterialCompositionChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }
        if (elements.chartManufacturer) {
            const chart = echarts.init(elements.chartManufacturer);
            renderTopManufacturersChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }
        if (elements.chartSpool) {
            const chart = echarts.init(elements.chartSpool);
            renderSpoolTypeChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }
        if (elements.chartCoverage) {
            const chart = echarts.init(elements.chartCoverage);
            renderDatabaseCoverageChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }
        if (elements.chartColor) {
            const chart = echarts.init(elements.chartColor);
            renderColorSpectrumChart(chart, state.dashboardMetrics);
            state.homeCharts.push(chart);
        }

        state.homeInitialized = true;
    }

    function resizeHomeCharts() {
        state.homeCharts.forEach((chart) => {
            if (chart) {
                chart.resize();
            }
        });
    }

    function disposeHomeCharts() {
        state.homeCharts.forEach((chart) => {
            if (chart) {
                chart.dispose();
            }
        });
        state.homeCharts = [];
        state.homeInitialized = false;
    }

    async function fetchJson(paths) {
        const errors = [];

        for (const path of paths) {
            try {
                const response = await fetch(path, { cache: "no-store" });
                if (!response.ok) {
                    throw new Error(path + " returned HTTP " + response.status);
                }
                return response.json();
            } catch (error) {
                errors.push(error.message);
            }
        }

        throw new Error(errors.join("; "));
    }

    async function fetchJsonWithPath(paths) {
        const errors = [];

        for (const path of paths) {
            try {
                const response = await fetch(path, { cache: "no-store" });
                if (!response.ok) {
                    throw new Error(path + " returned HTTP " + response.status);
                }
                return {
                    data: await response.json(),
                    path,
                };
            } catch (error) {
                errors.push(error.message);
            }
        }

        throw new Error(errors.join("; "));
    }

    function catalogQuery(value) {
        const text = value.trim().toLowerCase();
        const current = state.ids.has(text);
        const entry = !current && state.retired && Object.hasOwn(state.retired, text)
            ? state.retired[text] : null;
        const replacement = state.ids.has(entry?.replaced_by) ? entry.replaced_by : null;
        return { text, replacement, exact: current ? text : replacement, missingTare: elements.missingTare?.checked };
    }

    function matchesCatalog(item, query) {
        if (query.missingTare && !needsSpoolWeight(item)) return false;
        if (query.exact) return item.id === query.exact;
        return !query.text || searchText(item).includes(query.text);
    }

    async function loadRetirements() {
        state.registryStatus = "loading";
        try {
            const registry = await fetchJson([document.querySelector("#registry-link").href]);
            if (!registry?.retired || typeof registry.retired !== "object") throw new Error("Invalid registry");
            state.retired = registry.retired;
            state.registryStatus = "ready";
        } catch {
            state.registryStatus = "unavailable";
        }
        // The search or route can change while the request is in flight.
        if (window.location.hash.startsWith("#explorer")) renderFilteredResults(false);
    }

    function showIdLookup(query) {
        const panel = document.querySelector("#id-lookup");
        const message = document.querySelector("#id-message");
        const link = document.querySelector("#replacement-id");
        const copy = document.querySelector("#copy-replacement");
        const lookup = !state.ids.has(query.text) && /_\d+_\d+_[pcmrun]$/.test(query.text);
        if (lookup && state.registryStatus === "idle") loadRetirements();
        panel.hidden = !lookup || (state.registryStatus === "ready" && !query.replacement);
        link.hidden = copy.hidden = !query.replacement;
        if (panel.hidden) return;
        if (query.replacement) {
            message.textContent = "This ID was retired. Use the current catalog ID below.";
            link.textContent = query.replacement;
            link.href = catalogLink({ id: query.replacement });
        } else {
            message.textContent = state.registryStatus === "loading"
                ? "Checking retired IDs…"
                : "Retired IDs are unavailable. Reload to retry or open the registry.";
        }
    }

    function populateFilters(query = catalogQuery(elements.search.value)) {
        const material = elements.material.value;
        const manufacturer = elements.manufacturer.value;
        const diameter = elements.diameter.value;
        const spool = elements.spool.value;

        // Get filaments matching all filters except material
        const filamentsForMaterial = state.filaments.filter(function (item) {
            if (manufacturer && item.manufacturer !== manufacturer) return false;
            if (diameter && String(item.diameter) !== diameter) return false;
            if (spool && spoolValue(item) !== spool) return false;
            if (!matchesCatalog(item, query)) return false;
            return true;
        });

        // Get filaments matching all filters except manufacturer
        const filamentsForManufacturer = state.filaments.filter(function (item) {
            if (material && item.material !== material) return false;
            if (diameter && String(item.diameter) !== diameter) return false;
            if (spool && spoolValue(item) !== spool) return false;
            if (!matchesCatalog(item, query)) return false;
            return true;
        });

        // Get filaments matching all filters except diameter
        const filamentsForDiameter = state.filaments.filter(function (item) {
            if (material && item.material !== material) return false;
            if (manufacturer && item.manufacturer !== manufacturer) return false;
            if (spool && spoolValue(item) !== spool) return false;
            if (!matchesCatalog(item, query)) return false;
            return true;
        });

        // Get filaments matching all filters except spool type
        const filamentsForSpool = state.filaments.filter(function (item) {
            if (material && item.material !== material) return false;
            if (manufacturer && item.manufacturer !== manufacturer) return false;
            if (diameter && String(item.diameter) !== diameter) return false;
            if (!matchesCatalog(item, query)) return false;
            return true;
        });

        // Save currently selected values
        const currentMaterial = elements.material.value;
        const currentManufacturer = elements.manufacturer.value;
        const currentDiameter = elements.diameter.value;
        const currentSpool = elements.spool.value;

        // Repopulate selects
        populateSelect(elements.material, uniqueSorted(filamentsForMaterial.map((item) => item.material)));
        populateSelect(elements.manufacturer, uniqueSorted(filamentsForManufacturer.map((item) => item.manufacturer)));
        populateSelect(
            elements.diameter,
            uniqueSorted(filamentsForDiameter.map((item) => item.diameter)).sort((a, b) => Number(a) - Number(b)),
            function (value) {
                return value + " mm";
            }
        );
        populateSelect(elements.spool, uniqueSorted(filamentsForSpool.map((item) => spoolValue(item))), labelSpool);

        // Restore selected values
        elements.material.value = currentMaterial;
        elements.manufacturer.value = currentManufacturer;
        elements.diameter.value = currentDiameter;
        elements.spool.value = currentSpool;
    }

    function populateSelect(select, values, labeler) {
        const selected = select.value;
        const first = select.options[0];
        select.replaceChildren(first);

        // Keep an active filter even when the other filters produce no matches.
        // Removing it silently broadens the search and makes empty states misleading.
        if (selected && !values.map(String).includes(selected)) values = values.concat(selected);

        values.forEach(function (value) {
            if (value === "" || value === undefined || value === null) {
                return;
            }

            const option = document.createElement("option");
            option.value = String(value);
            option.textContent = labeler ? labeler(value) : String(value);
            select.appendChild(option);
        });
        select.value = selected;
    }

    function needsSpoolWeight(item) {
        return spoolValue(item) !== "refill" && !(item.spool_weight > 0);
    }

    function spoolWeightLabel(item) {
        if (spoolValue(item) === "refill") return "Not applicable";
        return needsSpoolWeight(item) ? "Not recorded" : formatNumber(item.spool_weight) + " g";
    }

    function spoolCoverage(items) {
        const byBrand = new Map();
        let recorded = 0;
        let missing = 0;
        for (const item of items) {
            const name = String(item.manufacturer || "Unknown");
            if (!byBrand.has(name)) byBrand.set(name, { name, recorded: 0, missing: 0 });
            if (spoolValue(item) === "refill") continue;
            const brand = byBrand.get(name);
            if (needsSpoolWeight(item)) {
                brand.missing++;
                missing++;
            } else {
                brand.recorded++;
                recorded++;
            }
        }
        const brands = Array.from(byBrand.values()).sort((a, b) =>
            b.missing - a.missing || a.name.localeCompare(b.name));
        return { brands, missing, recorded };
    }

    function renderSpoolCoverage() {
        const { brands, missing, recorded } = spoolCoverage(state.filaments);
        document.querySelector("#tare-coverage").textContent = formatNumber(recorded) + " of "
            + formatNumber(recorded + missing) + " non-refill variants have a recorded tare. "
            + formatNumber(missing) + " still need one.";
        const search = document.querySelector("#tare-search");
        const body = document.querySelector("#tare-brands");
        function renderBrands() {
            const query = search.value.trim().toLowerCase();
            const matches = brands.filter(brand => brand.name.toLowerCase().includes(query));
            document.querySelector("#tare-matches").textContent = matches.length
                ? formatNumber(matches.length) + " of " + formatNumber(brands.length) + " manufacturers"
                : "No matching manufacturers";
            body.replaceChildren(...matches.map(brand => {
                const row = document.createElement("tr");
                const header = document.createElement("th");
                header.scope = "row";
                const link = document.createElement("a");
                const params = new URLSearchParams({ manufacturer: brand.name });
                if (brand.missing) params.set("tare", "missing");
                link.href = "#explorer?" + params;
                link.textContent = brand.name;
                link.setAttribute("aria-label", brand.name + (brand.missing ? " — view missing weights" : " — browse all variants"));
                header.appendChild(link);
                row.append(header, textCell(formatNumber(brand.recorded)), textCell(formatNumber(brand.missing)));
                return row;
            }));
            body.closest(".coverage-scroll").scrollTop = 0;
        }
        search.addEventListener("input", renderBrands);
        renderBrands();
    }

    async function loadDonkieSummary() {
        const path = SERVED_FROM_PUBLIC_DIR ? "../contracts/" : "";
        const [tracker, pending] = await Promise.all([
            fetchJson([path + "upstream_status.json"]).catch(() => null),
            fetchJson([path + "donkie_pending.json"]).catch(() => null),
        ]);
        const date = tracker?.upstreams?.spoolmandb_upstream?.last_import_date;
        if (typeof date === "string" && /^\d{4}-\d{2}-\d{2}$/.test(date)
                && Number.isFinite(Date.parse(date)) && new Date(date).toISOString().startsWith(date)) {
            const stamp = document.querySelector("#donkie-date");
            stamp.dateTime = date;
            stamp.textContent = new Date(date).toLocaleDateString("en-GB", {
                day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
            });
            stamp.hidden = false;
        }
        const status = document.querySelector("#donkie-status");
        status.textContent = "";
        const items = pending?.items;
        if (pending?.version !== 1 || !items || typeof items !== "object" || Array.isArray(items)) {
            status.textContent = "Review list unavailable";
            return;
        }
        const entries = Object.entries(items);
        if (!entries.length) {
            status.textContent = "No items awaiting review";
            return;
        }
        const rows = entries.map(([id, item]) => {
            const row = document.createElement("li");
            const brand = document.createElement("strong");
            brand.textContent = typeof item?.manufacturer === "string" ? item.manufacturer : "Unknown manufacturer";
            const code = document.createElement("code");
            code.textContent = id;
            const reason = typeof item?.reason === "string" ? item.reason : "Details unavailable";
            row.append(brand, " · " + reason, code);
            return row;
        });
        document.querySelector("#donkie-items").replaceChildren(...rows);
        document.querySelector("#donkie-review-count").textContent = formatNumber(rows.length)
            + (rows.length === 1 ? " item" : " items") + " awaiting review";
        document.querySelector("#donkie-review").hidden = false;
    }

    function renderStats() {
        const manufacturers = new Set(state.filaments.map((item) => item.manufacturer).filter(Boolean));
        const materials = new Set(state.filaments.map((item) => item.material).filter(Boolean));
        const multicolor = state.filaments.filter((item) => Array.isArray(item.color_hexes) && item.color_hexes.length > 0);
        const productIds = state.filaments.filter(hasProductIds);
        const documents = state.filaments.filter(hasDocuments);

        elements.statFilaments.textContent = formatNumber(state.filaments.length);
        elements.statManufacturers.textContent = formatNumber(manufacturers.size);
        elements.statMaterials.textContent = formatNumber(materials.size) + " / " + formatNumber(state.materials.length);
        elements.statMulticolor.textContent = formatNumber(multicolor.length);
        elements.statProductIds.textContent = formatNumber(productIds.length);
        elements.statDocuments.textContent = formatNumber(documents.length);
        renderSpoolCoverage();
        const samples = state.filaments.filter(item => item.manufacturer === "Bambu Lab"
            && item.material === "TPU-75A" && item.diameter === 2.85 && isHex(item.color_hex));
        const sampleList = document.querySelector("#sample-colors");
        if (sampleList) {
            sampleList.replaceChildren(...samples.slice(0, 6).map(item => {
                const row = document.createElement("li");
                row.style.setProperty("--sample", "#" + item.color_hex);
                row.textContent = item.name;
                return row;
            }));
            document.querySelector("#sample-book").hidden = samples.length === 0;
        }
    }

    function barcodeNotice(text, filaments) {
        if (!/^(?:\d{8}|\d{12,14})$/.test(text)) return "";
        // Check the entire catalog even when filters hide the other package.
        const owners = filaments.filter(item =>
            item.eans?.includes(text) || item.eans_refill?.includes(text));
        if (owners.length < 2) return "";
        const first = owners[0];
        if (owners.some(item => item.weight !== first.weight || item.diameter !== first.diameter)) {
            return "This barcode appears on multiple sizes. Check the net weight and filament diameter on the label.";
        }
        if (owners.some(item => item.spool_type !== first.spool_type || item.is_refill !== first.is_refill)) {
            return "This barcode matches more than one package. Check the spool material and refill status.";
        }
        return "This barcode matches multiple products. Check the product name and color on the label.";
    }

    function renderFilteredResults(syncUrl = true) {
        const query = catalogQuery(elements.search.value);
        showIdLookup(query);
        const notice = document.querySelector("#barcode-notice");
        notice.textContent = barcodeNotice(query.text, state.filaments);
        notice.hidden = !notice.textContent;
        populateFilters(query);

        const material = elements.material.value;
        const manufacturer = elements.manufacturer.value;
        const diameter = elements.diameter.value;
        const spool = elements.spool.value;

        state.matches = state.filaments.filter(function (item) {
            if (material && item.material !== material) {
                return false;
            }
            if (manufacturer && item.manufacturer !== manufacturer) {
                return false;
            }
            if (diameter && String(item.diameter) !== diameter) {
                return false;
            }
            if (spool && spoolValue(item) !== spool) {
                return false;
            }
            if (!matchesCatalog(item, query)) {
                return false;
            }
            return true;
        });

        const pages = Math.max(1, Math.ceil(state.matches.length / MAX_RENDERED_ROWS));
        state.catalogPage = Math.min(state.catalogPage, pages - 1);
        const start = state.catalogPage * MAX_RENDERED_ROWS;
        const visible = state.matches.slice(start, start + MAX_RENDERED_ROWS);
        const fragment = document.createDocumentFragment();

        if (visible.length === 0) {
            fragment.appendChild(emptyRow("No filament variants match the current filters."));
        } else {
            visible.forEach(function (item) {
                fragment.appendChild(renderRow(item));
            });
        }

        elements.resultsBody.replaceChildren(fragment);
        const cards = document.querySelector("#catalog-cards");
        cards.replaceChildren(...visible.map(renderFilamentCard));
        if (!visible.length) {
            const empty = document.createElement("p");
            empty.className = "catalog-empty";
            empty.textContent = "No filaments match. Try a shorter search or reset the filters.";
            cards.appendChild(empty);
        }
        elements.resultsSummary.textContent =
            (visible.length ? formatNumber(start + 1) + "–" + formatNumber(start + visible.length) + " of " : "") + formatNumber(state.matches.length) + " matches";
        elements.activeFilters.textContent = describeFilters(query.text, material, manufacturer, diameter, spool);
        document.querySelector("#page-status").textContent = "Page " + (state.catalogPage + 1) + " of " + pages;
        document.querySelector("#previous-page").disabled = state.catalogPage === 0;
        document.querySelector("#next-page").disabled = state.catalogPage + 1 >= pages;
        if (syncUrl && window.location.hash.startsWith("#explorer")) {
            window.history.replaceState(null, "", catalogLink());
        }
    }

    function catalogLink(item) {
        const params = new URLSearchParams();
        const values = item ? { q: item.id } : {
            q: elements.search.value, manufacturer: elements.manufacturer.value,
            material: elements.material.value, diameter: elements.diameter.value, spool: elements.spool.value,
            tare: elements.missingTare.checked ? "missing" : "",
        };
        Object.entries(values).forEach(([key, value]) => { if (value) params.set(key, value); });
        return window.location.pathname + window.location.search + "#explorer" + (params.size ? "?" + params : "");
    }

    function restoreCatalogFilters() {
        const params = new URLSearchParams(window.location.hash.split("?")[1] || "");
        elements.search.value = params.get("q") || "";
        elements.missingTare.checked = params.get("tare") === "missing";
        for (const key of ["manufacturer", "material", "diameter", "spool"]) {
            const value = params.get(key) || "";
            const select = elements[key];
            if (value && !Array.from(select.options).some(option => option.value === value)) {
                const option = document.createElement("option");
                option.value = value;
                option.textContent = value;
                select.appendChild(option);
            }
            select.value = value;
        }
        state.catalogPage = 0;
    }

    function bindCatalogControls() {
        document.querySelector(".skip-link").addEventListener("click", function (event) {
            event.preventDefault();
            document.querySelector("#main-content").focus();
        });
        for (const view of ["cards", "table"]) {
            document.querySelector("#view-" + view).addEventListener("click", function () {
                state.catalogView = view;
                document.querySelector("#catalog-cards").hidden = view !== "cards";
                document.querySelector("#catalog-table").hidden = view !== "table";
                document.querySelector("#view-cards").setAttribute("aria-pressed", String(view === "cards"));
                document.querySelector("#view-table").setAttribute("aria-pressed", String(view === "table"));
            });
        }
        for (const [id, change] of [["previous-page", -1], ["next-page", 1]]) {
            document.querySelector("#" + id).addEventListener("click", function () {
                state.catalogPage = Math.max(0, state.catalogPage + change);
                renderFilteredResults();
            });
        }
        document.querySelector("#share-search").addEventListener("click", async function (event) {
            const button = event.currentTarget;
            try {
                await copyText(new URL(catalogLink(), window.location.href).href);
                button.textContent = "Link copied";
            } catch (error) {
                button.textContent = "Copy the URL from your address bar";
            }
            setTimeout(() => { button.textContent = "Copy search link"; }, 2000);
        });
    }

    // These historical IDs must remain addressable even after the ASA correction.
    const disputedPLA = new Map([
        ["printwithsmile_pla_refillplawhite_850_175_c", "8594196454317"],
        ["printwithsmile_pla_refillplablackvolkano_850_175_c", "8594196454324"],
        ["printwithsmile_pla_refillpladarkgrey_850_175_c", "8594196454331"],
    ]);

    function appendPackageNotice(parent, item) {
        if (item.is_refill && ((item.manufacturer === "Filanora" && item.weight === 50)
                || (item.manufacturer === "Protopasta" && item.weight === 100))) {
            const note = document.createElement("p");
            note.textContent = "This sample comes as a loose coil without a spool.";
            parent.append(note);
            return;
        }
        const barcode = disputedPLA.get(item.id);
        if (!barcode) return;
        const note = document.createElement("p");
        const link = document.createElement("a");
        link.href = "#explorer?q=" + barcode;
        link.textContent = "View ASA refill " + barcode;
        note.append("Unverified PLA package. The original barcode identifies ASA. ", link);
        parent.append(note);
    }

    function renderFilamentCard(item) {
        const card = document.createElement("article");
        card.className = "filament-card";
        const swatch = renderSwatch(item);
        const content = document.createElement("div");
        content.className = "filament-card-content";
        const brand = document.createElement("p");
        brand.className = "card-brand";
        brand.textContent = item.manufacturer;
        const title = document.createElement("h2");
        title.textContent = filamentDisplayName(item);
        const specs = document.createElement("p");
        specs.className = "card-specs";
        specs.textContent = formatNumber(item.weight) + " g · " + formatNumber(item.diameter) + " mm · " + labelSpool(spoolValue(item));
        const quality = document.createElement("p");
        quality.className = "card-quality";
        quality.textContent = (spoolValue(item) === "refill" ? "Refill" : needsSpoolWeight(item) ? "Spool weight missing" : "Spool weight recorded") + " · " + (hasDocuments(item) ? "Document linked" : "No document linked");
        const details = document.createElement("details");
        const summary = document.createElement("summary");
        summary.textContent = "Product details";
        const list = document.createElement("dl");
        for (const [label, value] of [
            ["Material", item.material], ["Spool tare", spoolWeightLabel(item)],
            ["Density", item.density == null ? "Not recorded" : item.density + " g/cm³"],
            ["Nozzle / bed", formatTemps(item)], ["Manufacturing origin", item.country_of_origin || "Not recorded"],
            ...(item.manufacturer === "NTH Grillon" ? [["Brand spelling", "Grilon3"]] : []),
            ...(item.fill ? [["Fill", item.fill]] : []),
            ["Translucent", item.translucent === true ? "Yes" : "Not marked"],
            ["Swatch alpha", displayNameApi.swatchAlpha ? displayNameApi.swatchAlpha(item) : "Unavailable"],
            ["Transmission distance", item.transmission_distance == null ? "Not recorded" : item.transmission_distance + " mm"],
            ["Color HEX", colorLabel(item)], ["Product codes", (item.codes || []).join(", ") || "Not recorded"],
            ["EAN / GTIN", (item.eans || []).concat(item.eans_refill || []).join(", ") || "Not recorded"],
            ["Public ID", item.id],
        ]) {
            const term = document.createElement("dt");
            term.textContent = label;
            const description = document.createElement("dd");
            description.textContent = value;
            list.append(term, description);
        }
        const links = document.createElement("div");
        links.className = "card-links";
        if (item.tds_url) links.appendChild(documentLink("TDS / product reference", item.tds_url));
        if (item.sds_url) links.appendChild(documentLink("SDS", item.sds_url));
        const permalink = document.createElement("a");
        permalink.href = catalogLink(item);
        permalink.textContent = "Link to this variant";
        const source = document.createElement("a");
        source.href = GITHUB_REPO + "/search?q=" + encodeURIComponent('"' + item.manufacturer + '" path:filaments') + "&type=code";
        source.textContent = "Find source data on GitHub";
        links.append(permalink, source);
        const note = document.createElement("p");
        note.className = "muted";
        note.textContent = "Field presence is not verification. Check the exact product and package against the linked evidence.";
        details.append(summary, list, links, note);
        content.append(brand, title, specs, quality);
        appendPackageNotice(content, item);
        content.append(details);
        card.append(swatch, content);
        return card;
    }

    function renderRow(item) {
        const row = document.createElement("tr");
        row.appendChild(cell(renderSwatch(item)));
        row.appendChild(textCell(item.manufacturer));

        const nameCell = document.createElement("td");
        const name = document.createElement("div");
        name.className = "filament-name";
        const displayName = filamentDisplayName(item);
        name.textContent = displayName;
        if (item.name && displayName !== item.name) {
            name.title = "Product name: " + item.name;
        }
        const id = document.createElement("div");
        id.className = "muted";
        id.textContent = item.id || "";
        nameCell.append(name, id);
        appendPackageNotice(nameCell, item);
        row.appendChild(nameCell);

        row.appendChild(textCell(item.material));
        row.appendChild(textCell(formatNumber(item.diameter) + " mm"));
        row.appendChild(textCell(formatNumber(item.weight) + " g"));
        row.appendChild(textCell(spoolWeightLabel(item)));
        row.appendChild(textCell(labelSpool(spoolValue(item))));
        row.appendChild(textCell(formatTemps(item)));
        row.appendChild(item.tds_url ? cell(documentLink("Open TDS", item.tds_url)) : textCell("-"));
        return row;
    }

    function renderSwatch(item) {
        const swatch = document.createElement("div");
        swatch.className = "swatch";
        const label = colorLabel(item) || "Color Swatch";
        swatch.title = label;
        swatch.setAttribute("role", "img");
        swatch.setAttribute("aria-label", label);
        swatch.style.background = colorBackground(item);
        return swatch;
    }

    function documentLink(label, url) {
        try {
            if (!["http:", "https:"].includes(new URL(url).protocol)) throw new Error("Unsupported URL");
        } catch (error) {
            const unavailable = document.createElement("span");
            unavailable.textContent = label + " unavailable (invalid URL)";
            return unavailable;
        }
        const link = document.createElement("a");
        link.className = "tag tag-orange tag-link";
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = label;
        link.setAttribute("aria-label", "Open " + label + " document");
        return link;
    }

    function cell(child) {
        const td = document.createElement("td");
        td.appendChild(child);
        return td;
    }

    function textCell(text) {
        const td = document.createElement("td");
        td.textContent = text || "-";
        return td;
    }

    function emptyRow(message) {
        const row = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 10;
        td.textContent = message;
        row.appendChild(td);
        return row;
    }

    function filamentDisplayName(item) {
        const displayName = displayNameApi.getDisplayName(item);
        return displayName || "Unnamed filament";
    }

    function searchText(item) {
        if (searchCache.has(item)) return searchCache.get(item);
        const metadata = [
            item.tds_url ? "tds datasheet document" : ""
        ].filter(Boolean).join(" ");
        const text = (displayNameApi.buildFilamentSearchText(item) + " " + metadata + " " + (item.id || "")).toLowerCase();
        searchCache.set(item, text);
        return text;
    }

    function describeFilters(query, material, manufacturer, diameter, spool) {
        const parts = [];
        if (query) {
            parts.push('search "' + query + '"');
        }
        if (material) {
            parts.push("material " + material);
        }
        if (manufacturer) {
            parts.push("manufacturer " + manufacturer);
        }
        if (diameter) {
            parts.push("diameter " + diameter + " mm");
        }
        if (spool) {
            parts.push("packaging " + labelSpool(spool));
        }
        if (elements.missingTare.checked) parts.push("missing spool weight");
        return parts.length > 0 ? parts.join(" / ") : "No filters applied.";
    }

    function formatTemps(item) {
        const extruder = item.extruder_temp ? item.extruder_temp + " C" : formatRange(item.extruder_temp_range);
        const bed = item.bed_temp ? item.bed_temp + " C" : formatRange(item.bed_temp_range);
        if (!extruder && !bed) {
            return "-";
        }
        return "E " + (extruder || "-") + " / B " + (bed || "-");
    }

    function formatRange(value) {
        if (!Array.isArray(value) || value.length !== 2) {
            return "";
        }
        return value[0] + "-" + value[1] + " C";
    }

    function colorBackground(item) {
        if (item.color_hex && isHex(item.color_hex)) {
            return "#" + item.color_hex;
        }

        if (Array.isArray(item.color_hexes) && item.color_hexes.length > 0) {
            const safeColors = item.color_hexes.filter(isHex).map((value) => "#" + value);
            if (safeColors.length > 0) {
                const step = 100 / safeColors.length;
                const stops = safeColors.map(function (color, index) {
                    const start = Math.round(index * step);
                    const end = Math.round((index + 1) * step);
                    return color + " " + start + "% " + end + "%";
                });
                return "linear-gradient(90deg, " + stops.join(", ") + ")";
            }
        }

        return "#f6f6f6";
    }

    function colorLabel(item) {
        if (item.color_hex) {
            return "#" + item.color_hex;
        }
        if (Array.isArray(item.color_hexes)) {
            return item.color_hexes.map((hex) => "#" + hex).join(", ");
        }
        return "No color";
    }

    function isHex(value) {
        return /^[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$/.test(String(value));
    }

    function hasProductIds(item) {
        return [item.codes, item.eans, item.eans_refill].some(function (value) {
            return Array.isArray(value) && value.length > 0;
        });
    }

    function hasDocuments(item) {
        return Boolean(item.tds_url || item.sds_url);
    }

    function uniqueSorted(values) {
        return Array.from(new Set(values.filter((value) => value !== undefined && value !== null))).sort(function (a, b) {
            return String(a).localeCompare(String(b), undefined, { numeric: true, sensitivity: "base" });
        });
    }

    function spoolValue(item) {
        return displayNameApi.getSpoolValue(item);
    }

    function labelSpool(value) {
        if (value === "none") {
            return "Not specified";
        }
        return String(value).replace(/^\w/, function (letter) {
            return letter.toUpperCase();
        });
    }

    function formatNumber(value) {
        if (value === undefined || value === null || value === "") {
            return "-";
        }
        return numberFormat.format(value);
    }

    function bindQualityDashboard() {
        if (!elements.qualityFilter) {
            return;
        }

        elements.qualityFilter.addEventListener("change", renderQualityIssues);
    }

    function computeAndRenderQuality() {
        const materialSet = new Set(state.materials.map((item) => item.material).filter(Boolean));
        const idCounts = new Map();
        const issueRecords = new Map();
        const metrics = {
            total: state.filaments.length,
            actionable: 0,
            duplicateIds: 0,
            unknownMaterials: 0,
            invalidColors: 0,
            missingSize: 0,
            missingTemps: 0,
            missingProductIds: 0,
            multicolor: 0,
            displayName: 0,
            tempCoverage: 0,
            productIdCoverage: 0,
        };

        state.filaments.forEach(function (item) {
            if (!item.id) {
                return;
            }
            idCounts.set(item.id, (idCounts.get(item.id) || 0) + 1);
        });

        state.qualityIssues = [];
        state.filaments.forEach(function (item) {
            if (item.id && idCounts.get(item.id) > 1) {
                addQualityIssue(item, "duplicate-id", "ID appears " + idCounts.get(item.id) + " times.");
            }
            if (item.material && !materialSet.has(item.material)) {
                addQualityIssue(item, "unknown-material", "No shared material default is published for this material.");
            }
            if (!hasValidColor(item)) {
                addQualityIssue(item, "invalid-color", "Missing or invalid color hex data.");
            }
            if (!isPositiveNumber(item.weight) || !isPositiveNumber(item.diameter)) {
                addQualityIssue(item, "missing-size", "Weight or diameter is missing or not positive.");
            }
            if (!hasTemperatureData(item)) {
                addQualityIssue(item, "missing-temp", "Extruder or bed temperature data is missing.");
            }
            if (!hasProductIds(item)) {
                addQualityIssue(item, "missing-product-id", "No product code, platform variant ID, EAN, or refill EAN is published for this variant.");
            }
            if (Array.isArray(item.color_hexes) && item.color_hexes.length > 0) {
                addQualityIssue(item, "multicolor", "Multi-color row. Verify color order and direction from source evidence.");
            }
            if (item.name && filamentDisplayName(item) !== item.name) {
                addQualityIssue(
                    item,
                    "display-name",
                    'Explorer will display "' + filamentDisplayName(item) + '" from product name "' + item.name + '".'
                );
            }
        });

        state.qualityIssues.forEach(function (issue) {
            const categoryKey = issue.category + "::" + issue.id;
            if (!issueRecords.has(categoryKey)) {
                issueRecords.set(categoryKey, true);
                if (issue.category === "duplicate-id") {
                    metrics.duplicateIds += 1;
                } else if (issue.category === "unknown-material") {
                    metrics.unknownMaterials += 1;
                } else if (issue.category === "invalid-color") {
                    metrics.invalidColors += 1;
                } else if (issue.category === "missing-size") {
                    metrics.missingSize += 1;
                } else if (issue.category === "missing-temp") {
                    metrics.missingTemps += 1;
                } else if (issue.category === "missing-product-id") {
                    metrics.missingProductIds += 1;
                } else if (issue.category === "multicolor") {
                    metrics.multicolor += 1;
                } else if (issue.category === "display-name") {
                    metrics.displayName += 1;
                }
            }
        });

        metrics.actionable = state.qualityIssues.filter(function (issue) {
            return issue.severity !== "Info";
        }).length;
        metrics.tempCoverage = percentLabel(
            state.filaments.filter(hasTemperatureData).length,
            metrics.total
        );
        metrics.productIdCoverage = percentLabel(
            state.filaments.filter(hasProductIds).length,
            metrics.total
        );

        state.qualityMetrics = metrics;
        renderQualitySummary();
        renderQualityIssues();
    }

    function addQualityIssue(item, category, detail) {
        state.qualityIssues.push({
            category,
            severity: qualitySeverity(category),
            id: item.id || "-",
            manufacturer: item.manufacturer || "-",
            name: item.name || "Unnamed filament",
            detail,
        });
    }

    function renderQualitySummary() {
        if (!elements.qualitySummary || !state.qualityMetrics) {
            return;
        }

        const metrics = state.qualityMetrics;
        const status = metrics.actionable === 0 ? "Ready" : formatNumber(metrics.actionable);
        const statusLabel = metrics.actionable === 0 ? "No actionable issues" : "Actionable issues";
        const cards = [
            ["Quality status", status, statusLabel],
            ["No defaults", formatNumber(metrics.unknownMaterials), "Not in materials.json"],
            ["Invalid colors", formatNumber(metrics.invalidColors), "Missing or invalid hex"],
            ["Temp coverage", metrics.tempCoverage, "Extruder and bed data"],
            ["Rows with product IDs", metrics.productIdCoverage, "Product ID coverage"],
            ["Multi-color rows", formatNumber(metrics.multicolor), "Informational review signal"],
            ["Display-name hints", formatNumber(metrics.displayName), "Explorer composes material + name"],
        ];

        elements.qualitySummary.replaceChildren(renderMetricCards(cards));
    }

    function renderQualityIssues() {
        if (!elements.qualityIssuesBody || !elements.qualityMeta) {
            return;
        }

        const filter = elements.qualityFilter ? elements.qualityFilter.value : "actionable";
        const filtered = filterQualityIssues(filter);
        const visible = filtered.slice(0, MAX_QUALITY_ROWS);
        const fragment = document.createDocumentFragment();

        if (visible.length === 0) {
            fragment.appendChild(emptyQualityRow("No matching quality signals for this filter."));
        } else {
            visible.forEach(function (issue) {
                fragment.appendChild(renderQualityRow(issue));
            });
        }

        elements.qualityIssuesBody.replaceChildren(fragment);
        elements.qualityMeta.textContent =
            "Showing " + formatNumber(visible.length) + " of " + formatNumber(filtered.length) + " " + qualityFilterLabel(filter) + ".";
    }

    function filterQualityIssues(filter) {
        if (filter === "all") {
            return state.qualityIssues;
        }
        if (filter === "actionable") {
            return state.qualityIssues.filter(function (issue) {
                return issue.severity !== "Info";
            });
        }
        return state.qualityIssues.filter(function (issue) {
            return issue.category === filter;
        });
    }

    function renderQualityRow(issue) {
        const row = document.createElement("tr");
        row.appendChild(cell(severityTag(issue.severity)));
        row.appendChild(textCell(qualityCategoryLabel(issue.category)));

        const filament = document.createElement("td");
        const name = document.createElement("div");
        name.className = "filament-name";
        name.textContent = issue.manufacturer + " / " + issue.name;
        const id = document.createElement("div");
        id.className = "muted";
        id.textContent = issue.id;
        filament.append(name, id);
        row.appendChild(filament);

        row.appendChild(textCell(issue.detail));
        return row;
    }

    function severityTag(severity) {
        const span = document.createElement("span");
        span.className = "tag severity-" + severity.toLowerCase();
        span.textContent = severity;
        return span;
    }

    function emptyQualityRow(message) {
        const row = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 4;
        td.textContent = message;
        row.appendChild(td);
        return row;
    }

    function renderQualityError(message) {
        if (elements.qualitySummary) {
            elements.qualitySummary.replaceChildren(renderMetricCards([["Quality status", "Error", "Data not available"]]));
        }
        if (elements.qualityIssuesBody) {
            elements.qualityIssuesBody.replaceChildren(emptyQualityRow(message));
        }
        if (elements.qualityMeta) {
            elements.qualityMeta.textContent = "Quality checks could not run.";
        }
    }

    function qualitySeverity(category) {
        if (category === "duplicate-id" || category === "invalid-color") {
            return "Critical";
        }
        if (category === "missing-size") {
            return "Warning";
        }
        return "Info";
    }

    function qualityCategoryLabel(category) {
        const labels = {
            "duplicate-id": "Duplicate ID",
            "unknown-material": "No material default",
            "invalid-color": "Invalid color",
            "missing-size": "Missing size data",
            "missing-temp": "Missing temperatures",
            "missing-product-id": "Missing product IDs",
            multicolor: "Multi-color row",
            "display-name": "Display-name hint",
        };
        return labels[category] || category;
    }

    function qualityFilterLabel(filter) {
        if (filter === "all") {
            return "tracked signals";
        }
        if (filter === "actionable") {
            return "actionable issues";
        }
        return qualityCategoryLabel(filter).toLowerCase() + " signals";
    }

    function hasValidColor(item) {
        if (item.color_hex) {
            return isHex(item.color_hex);
        }
        if (Array.isArray(item.color_hexes) && item.color_hexes.length > 0) {
            return item.color_hexes.every(isHex);
        }
        return false;
    }

    function hasTemperatureData(item) {
        return Boolean(item.extruder_temp || validRange(item.extruder_temp_range)) &&
            Boolean(item.bed_temp || validRange(item.bed_temp_range));
    }

    function validRange(value) {
        return Array.isArray(value) && value.length === 2 && value.every(function (item) {
            return item !== undefined && item !== null && item !== "";
        });
    }

    function isPositiveNumber(value) {
        return typeof value === "number" && value > 0;
    }

    function percentLabel(count, total) {
        if (!total) {
            return "0%";
        }
        const rounded = Math.round((count / total) * 100);
        if (rounded === 0 && count > 0) {
            return "<1%";
        }
        return rounded + "%";
    }

    async function loadSchemas() {
        if (!elements.schemaChoice) {
            return;
        }

        setSchemaStatus("Loading schemas...");
        await Promise.all(Object.entries(SCHEMA_CONFIG).map(async function ([kind, config]) {
            delete state.schemas[kind];
            delete state.schemaErrors[kind];
            try {
                const result = await fetchJsonWithPath(config.paths);
                state.schemas[kind] = result.data;
                state.schemaPaths[kind] = result.path;
            } catch (error) {
                state.schemaErrors[kind] = "Could not load " + config.file + ": " + error.message;
            }
        }));
        renderSchemaViewer();
    }

    function bindSchemaViewer() {
        if (!elements.schemaChoice) {
            return;
        }

        elements.schemaChoice.addEventListener("change", renderSchemaViewer);
        updateSchemaLinks();
    }

    function renderSchemaViewer() {
        const kind = elements.schemaChoice ? elements.schemaChoice.value : "filament";
        const schema = state.schemas[kind];
        updateSchemaLinks();

        if (!schema) {
            const error = state.schemaErrors[kind];
            setSchemaStatus(error || "Loading " + SCHEMA_CONFIG[kind].title + "...", Boolean(error));
            renderSchemaError(error || "Schema is still loading.", error ? "Unavailable" : "Loading");
            return;
        }

        const fields = collectSchemaFields(schema);
        renderSchemaSummary(schema, fields);
        renderSchemaFields(fields);
        setSchemaStatus(SCHEMA_CONFIG[kind].title + " loaded from " + (state.schemaPaths[kind] || SCHEMA_CONFIG[kind].file) + ".");
    }

    function updateSchemaLinks() {
        if (!elements.schemaChoice) {
            return;
        }
        const kind = elements.schemaChoice.value;
        const config = SCHEMA_CONFIG[kind];
        const path = state.schemaPaths[kind] || config.file;
        const url = new URL(path, window.location.href).href;

        if (elements.schemaOpenLink) {
            elements.schemaOpenLink.href = path;
            elements.schemaOpenLink.textContent = "Open " + config.file;
        }
        if (elements.schemaCopyUrl) {
            elements.schemaCopyUrl.textContent = url;
        }
    }

    function renderSchemaSummary(schema, fields) {
        if (!elements.schemaSummary) {
            return;
        }

        const topLevelProperties = topLevelPropertyCount(schema);
        const requiredFields = fields.filter(function (field) {
            return field.required;
        }).length;
        const cards = [
            ["Root type", schemaTypeName(schema), "Schema root"],
            ["Top properties", formatNumber(topLevelProperties), "Immediate fields"],
            ["Required fields", formatNumber(requiredFields), "Across nested objects"],
            ["Field rows", formatNumber(fields.length), "Rendered paths"],
        ];
        elements.schemaSummary.replaceChildren(renderMetricCards(cards));
    }

    function renderSchemaFields(fields) {
        if (!elements.schemaFieldsBody) {
            return;
        }

        const visible = fields.slice(0, 120);
        const fragment = document.createDocumentFragment();

        if (visible.length === 0) {
            fragment.appendChild(emptySchemaRow("No schema fields found."));
        } else {
            visible.forEach(function (field) {
                const row = document.createElement("tr");
                row.appendChild(schemaCell(field.path, "schema-path"));
                row.appendChild(cell(schemaRequiredTag(field.required)));
                row.appendChild(schemaCell(field.type, "schema-type"));
                row.appendChild(schemaCell(field.note || "-", "schema-note-cell"));
                fragment.appendChild(row);
            });
        }

        elements.schemaFieldsBody.replaceChildren(fragment);
    }

    function collectSchemaFields(schema) {
        const fields = [];
        walkSchemaNode(schema, "", false, fields, new Set());
        return fields.filter(function (field) {
            return field.path;
        });
    }

    function walkSchemaNode(node, path, required, fields, seen) {
        if (!node || typeof node !== "object") {
            return;
        }

        const seenKey = path + "::" + schemaTypeName(node);
        if (seen.has(seenKey)) {
            return;
        }
        seen.add(seenKey);

        if (path && !(path.endsWith("[]") && node.properties)) {
            fields.push({
                path,
                required,
                type: describeSchemaNode(node),
                note: node.$comment || "",
            });
        }

        if (node.type === "array" && node.items) {
            walkSchemaNode(node.items, path ? path + "[]" : "[]", false, fields, seen);
            return;
        }

        if (!node.properties) {
            return;
        }

        const requiredSet = new Set(Array.isArray(node.required) ? node.required : []);
        Object.keys(node.properties).forEach(function (name) {
            walkSchemaNode(node.properties[name], path ? path + "." + name : name, requiredSet.has(name), fields, seen);
        });
    }

    function describeSchemaNode(node) {
        const parts = [];
        parts.push(schemaTypeName(node));

        if (Array.isArray(node.enum)) {
            parts.push("enum: " + node.enum.map(function (value) {
                return value === null ? "null" : String(value);
            }).join(", "));
        }
        if (node.oneOf) {
            parts.push("oneOf " + node.oneOf.length + " variants");
        }
        if (node.pattern) {
            parts.push("pattern " + node.pattern);
        }
        if (node.format) {
            parts.push("format " + node.format);
        }
        if (node.minItems !== undefined) {
            parts.push("minItems " + node.minItems);
        }
        if (node.maxItems !== undefined) {
            parts.push("maxItems " + node.maxItems);
        }
        if (node.uniqueItems) {
            parts.push("unique");
        }
        if (node.minimum !== undefined) {
            parts.push("min " + node.minimum);
        }
        if (node.exclusiveMinimum !== undefined) {
            parts.push("exclusiveMin " + node.exclusiveMinimum);
        }

        return parts.join(" / ");
    }

    function schemaTypeName(node) {
        if (Array.isArray(node.type)) {
            return node.type.join(" | ");
        }
        if (node.type) {
            if (node.type === "array" && node.items) {
                return "array of " + schemaTypeName(node.items);
            }
            return node.type;
        }
        if (node.enum) {
            return "enum";
        }
        if (node.oneOf) {
            return "oneOf";
        }
        return "schema";
    }

    function topLevelPropertyCount(schema) {
        if (schema.properties) {
            return Object.keys(schema.properties).length;
        }
        if (schema.items && schema.items.properties) {
            return Object.keys(schema.items.properties).length;
        }
        return 0;
    }

    function schemaCell(text, className) {
        const td = document.createElement("td");
        td.className = className;
        td.textContent = text || "-";
        return td;
    }

    function schemaRequiredTag(required) {
        const span = document.createElement("span");
        span.className = required ? "tag tag-orange" : "tag";
        span.textContent = required ? "Required" : "Optional";
        return span;
    }

    function emptySchemaRow(message) {
        const row = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 4;
        td.textContent = message;
        row.appendChild(td);
        return row;
    }

    function renderSchemaError(message, status = "Unavailable") {
        if (elements.schemaSummary) {
            elements.schemaSummary.replaceChildren(renderMetricCards([["Schema status", status, "Selected schema"]]));
        }
        if (elements.schemaFieldsBody) {
            elements.schemaFieldsBody.replaceChildren(emptySchemaRow(message));
        }
    }

    function setSchemaStatus(message, isError) {
        if (!elements.schemaStatus) {
            return;
        }
        elements.schemaStatus.textContent = message;
        elements.schemaStatus.classList.toggle("status-text-error", Boolean(isError));
    }

    function renderMetricCards(cards) {
        const fragment = document.createDocumentFragment();
        cards.forEach(function (card) {
            const article = document.createElement("article");
            article.className = "stat-card";
            const label = document.createElement("span");
            label.textContent = card[0];
            const value = document.createElement("strong");
            value.textContent = card[1];
            const detail = document.createElement("small");
            detail.textContent = card[2];
            article.append(label, value, detail);
            fragment.appendChild(article);
        });
        return fragment;
    }

    function bindContributorHelper() {
        if (!elements.contributorSourceInput) {
            return;
        }

        elements.contributorSourceInput.addEventListener("input", function () {
            renderContributorSourceFinder();
        });
    }

    function buildManufacturerIndex() {
        state.manufacturerCounts = new Map();
        state.filaments.forEach(function (item) {
            if (!item.manufacturer) {
                return;
            }

            const name = String(item.manufacturer);
            state.manufacturerCounts.set(name, (state.manufacturerCounts.get(name) || 0) + 1);
        });
    }

    function renderContributorSourceFinder(forcedMessage) {
        if (!elements.contributorSourceResults) {
            return;
        }

        if (forcedMessage) {
            elements.contributorSourceResults.replaceChildren(sourceFinderMessage(forcedMessage));
            return;
        }

        if (state.manufacturerCounts.size === 0) {
            elements.contributorSourceResults.replaceChildren(sourceFinderMessage("No manufacturer data loaded yet."));
            return;
        }

        const query = elements.contributorSourceInput ? elements.contributorSourceInput.value.trim().toLowerCase() : "";

        if (!query) {
            elements.contributorSourceResults.replaceChildren(
                sourceFinderMessage("Type a manufacturer name to see matches.")
            );
            return;
        }

        const allMatches = Array.from(state.manufacturerCounts.entries())
            .filter(function (entry) {
                return entry[0].toLowerCase().includes(query);
            })
            .sort(function (a, b) {
                return a[0].localeCompare(b[0], undefined, { numeric: true, sensitivity: "base" });
            });
        const matches = allMatches.slice(0, SOURCE_FINDER_LIMIT);

        if (matches.length === 0) {
            elements.contributorSourceResults.replaceChildren(
                sourceFinderMessage('No manufacturers match "' + query + '".')
            );
            return;
        }

        const fragment = document.createDocumentFragment();
        matches.forEach(function (entry) {
            fragment.appendChild(renderSourceFinderHit(entry[0], entry[1]));
        });
        if (allMatches.length > SOURCE_FINDER_LIMIT) {
            fragment.appendChild(
                sourceFinderMessage("Showing first " + SOURCE_FINDER_LIMIT + " matches. Refine the search to narrow it down.")
            );
        }
        elements.contributorSourceResults.replaceChildren(fragment);
    }

    function sourceFinderMessage(message) {
        const item = document.createElement("li");
        item.className = "source-empty";
        item.textContent = message;
        return item;
    }

    function renderSourceFinderHit(name, count) {
        const item = document.createElement("li");
        item.className = "source-hit";

        const meta = document.createElement("div");
        meta.className = "source-hit-meta";

        const title = document.createElement("strong");
        title.textContent = name;

        const variants = document.createElement("span");
        variants.className = "muted";
        variants.textContent = formatNumber(count) + " variants in catalog";

        meta.append(title, variants);

        const link = document.createElement("a");
        link.className = "button";
        link.href = githubSearchUrl(name);
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "Search on GitHub";

        item.append(meta, link);
        return item;
    }

    function githubSearchUrl(manufacturer) {
        const query = manufacturer + " path:filaments";
        return GITHUB_REPO + "/search?q=" + encodeURIComponent(query) + "&type=code";
    }

    function setStatus(message, isError) {
        elements.loadStatus.textContent = message;
        elements.loadStatus.parentElement.classList.toggle("status-error", Boolean(isError));
        if (!isError && message.startsWith("Loaded")) {
            elements.loadStatus.parentElement.style.display = "none";
        } else {
            elements.loadStatus.parentElement.style.display = "";
        }
    }

    function bindCopyButtons() {
        document.querySelectorAll("[data-copy]").forEach(function (button) {
            button.addEventListener("click", async function () {
                const target = document.querySelector(button.getAttribute("data-copy"));
                if (!target) {
                    return;
                }
                const text = target.textContent.trim() || EXTERNAL_DB_URL;
                const previous = Array.from(button.childNodes, node => node.cloneNode(true));
                try {
                    await copyText(text);
                    button.textContent = "Copied";
                } catch (error) {
                    button.textContent = "Copy failed";
                }
                window.setTimeout(function () {
                    button.replaceChildren(...previous);
                }, 1200);
            });
        });
    }

    async function copyText(text) {
        if (navigator.clipboard && window.isSecureContext) {
            try {
                await navigator.clipboard.writeText(text);
                return;
            } catch (error) {
                // Fall back for automated browsers and strict clipboard prompts.
            }
        }

        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.setAttribute("readonly", "");
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        const copied = document.execCommand("copy");
        textarea.remove();

        if (!copied) {
            throw new Error("Copy command failed");
        }
    }

    function updateSchemaLines() {
        const canvas = document.querySelector("#schema-canvas");
        const svg = document.querySelector("#schema-svg");
        if (!canvas || !svg) return;

        const rectCanvas = canvas.getBoundingClientRect();
        if (rectCanvas.width === 0 || rectCanvas.height === 0) return;

        // Clear existing paths (except defs/markers)
        const paths = svg.querySelectorAll("path:not([id])");
        paths.forEach(p => p.remove());

        const connections = [
            { fromId: "row-mfg-pk", toId: "row-fil-mfg-fk", fromDir: "right", toDir: "left" },
            { fromId: "row-mat-pk", toId: "row-fil-mat-fk", fromDir: "right", toDir: "left" },
            { fromId: "row-dia-pk", toId: "row-fil-dia-fk", fromDir: "left", toDir: "right" },
            { fromId: "row-col-pk", toId: "row-fil-col-fk", fromDir: "left", toDir: "right" },
            { fromId: "row-weight-pk", toId: "row-fil-weight-fk", fromDir: "left", toDir: "right" },
            { fromId: "row-spool-pk", toId: "row-weight-spool-fk", fromDir: "right", toDir: "left" }
        ];

        connections.forEach((conn) => {
            const fromEl = document.getElementById(conn.fromId);
            const toEl = document.getElementById(conn.toId);
            if (!fromEl || !toEl) return;

            const rectFrom = fromEl.getBoundingClientRect();
            const rectTo = toEl.getBoundingClientRect();

            let x1 = 0, y1 = 0, x2 = 0, y2 = 0;

            if (conn.fromDir === "right") {
                x1 = rectFrom.right - rectCanvas.left;
            } else {
                x1 = rectFrom.left - rectCanvas.left;
            }
            y1 = (rectFrom.top + rectFrom.bottom) / 2 - rectCanvas.top;

            if (conn.toDir === "right") {
                x2 = rectTo.right - rectCanvas.left;
            } else {
                x2 = rectTo.left - rectCanvas.left;
            }
            y2 = (rectTo.top + rectTo.bottom) / 2 - rectCanvas.top;

            const dx = Math.abs(x2 - x1) * 0.4;
            const cpx1 = conn.fromDir === "right" ? x1 + dx : x1 - dx;
            const cpx2 = conn.toDir === "right" ? x2 + dx : x2 - dx;

            const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
            path.setAttribute("d", `M ${x1} ${y1} C ${cpx1} ${y1}, ${cpx2} ${y2}, ${x2} ${y2}`);
            path.setAttribute("fill", "none");
            path.setAttribute("stroke", "var(--orange-dark)");
            path.setAttribute("stroke-width", "2");
            path.setAttribute("marker-end", "url(#arrow)");
            path.setAttribute("data-from", conn.fromId);
            path.setAttribute("data-to", conn.toId);

            svg.appendChild(path);
        });
    }

    function bindSchemaInteractions() {
        const rows = document.querySelectorAll(".db-table-row");
        const cards = document.querySelectorAll(".db-table-card");

        cards.forEach((card) => {
            card.addEventListener("mouseenter", () => {
                const tableId = card.id;
                const svg = document.querySelector("#schema-svg");
                if (!svg) return;
                const paths = svg.querySelectorAll("path");
                paths.forEach((path) => {
                    const fromId = path.getAttribute("data-from");
                    const toId = path.getAttribute("data-to");
                    if (!fromId || !toId) return;

                    const fromRow = document.getElementById(fromId);
                    const toRow = document.getElementById(toId);
                    if ((fromRow && fromRow.closest(".db-table-card").id === tableId) || 
                        (toRow && toRow.closest(".db-table-card").id === tableId)) {
                        path.setAttribute("stroke", "var(--orange)");
                        path.setAttribute("stroke-width", "3.5");
                        path.style.filter = "drop-shadow(0 0 4px rgba(245, 158, 11, 0.6))";
                    } else {
                        path.setAttribute("stroke", "rgba(255, 255, 255, 0.06)");
                    }
                });
            });

            card.addEventListener("mouseleave", () => {
                const svg = document.querySelector("#schema-svg");
                if (!svg) return;
                const paths = svg.querySelectorAll("path");
                paths.forEach((path) => {
                    path.setAttribute("stroke", "var(--orange-dark)");
                    path.setAttribute("stroke-width", "2");
                    path.style.filter = "none";
                });
            });
        });

        rows.forEach((row) => {
            row.addEventListener("mouseenter", () => {
                const rowId = row.id;
                const svg = document.querySelector("#schema-svg");
                if (!svg) return;
                const paths = svg.querySelectorAll("path");
                paths.forEach((path) => {
                    const fromId = path.getAttribute("data-from");
                    const toId = path.getAttribute("data-to");
                    if (fromId === rowId || toId === rowId) {
                        path.setAttribute("stroke", "var(--orange)");
                        path.setAttribute("stroke-width", "4");
                        path.style.filter = "drop-shadow(0 0 6px rgba(245, 158, 11, 0.8))";
                        
                        const fromEl = document.getElementById(fromId);
                        const toEl = document.getElementById(toId);
                        if (fromEl) fromEl.classList.add("row-highlight");
                        if (toEl) toEl.classList.add("row-highlight");
                    } else {
                        path.setAttribute("stroke", "rgba(255, 255, 255, 0.04)");
                    }
                });
            });

            row.addEventListener("mouseleave", () => {
                const svg = document.querySelector("#schema-svg");
                if (!svg) return;
                const paths = svg.querySelectorAll("path");
                paths.forEach((path) => {
                    path.setAttribute("stroke", "var(--orange-dark)");
                    path.setAttribute("stroke-width", "2");
                    path.style.filter = "none";
                    
                    const fromId = path.getAttribute("data-from");
                    const toId = path.getAttribute("data-to");
                    const fromEl = document.getElementById(fromId);
                    const toEl = document.getElementById(toId);
                    if (fromEl) fromEl.classList.remove("row-highlight");
                    if (toEl) toEl.classList.remove("row-highlight");
                });
            });
        });
    }
})();
