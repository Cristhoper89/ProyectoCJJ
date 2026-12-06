const CONFIGURATION_API_URL = window.CabanaRoutes.apiBaseUrl;

let company = null;
let systemConfiguration = null;
let editing = false;
let saving = false;
let editingSystemConfiguration = false;
let savingSystemConfiguration = false;

const configurationForm = document.getElementById("configurationForm");
const configurationMessage = document.getElementById("configurationMessage");
const configurationLoading = document.getElementById("configurationLoading");
const configurationRestricted = document.getElementById("configurationRestricted");
const configurationEmpty = document.getElementById("configurationEmpty");
const configurationRetry = document.getElementById("configurationRetry");
const editConfiguration = document.getElementById("editConfiguration");
const cancelConfiguration = document.getElementById("cancelConfiguration");
const saveConfiguration = document.getElementById("saveConfiguration");
const automaticPrint = document.getElementById("automaticPrint");
const companyInputs = [...configurationForm.querySelectorAll(".configuration-field input:not([type='file'])")];
const mainLogoPreview = document.getElementById("mainLogoPreview");
const mainLogoFile = document.getElementById("mainLogoFile");
const saveMainLogo = document.getElementById("saveMainLogo");
const systemConfigurationForm = document.getElementById("systemConfigurationForm");
const automaticTip = document.getElementById("automaticTip");
const tipPercent = document.getElementById("tipPercent");
const lowStockAlert = document.getElementById("lowStockAlert");
const editSystemConfiguration = document.getElementById("editSystemConfiguration");
const cancelSystemConfiguration = document.getElementById("cancelSystemConfiguration");
const saveSystemConfiguration = document.getElementById("saveSystemConfiguration");
let logoPreviewObjectUrl = null;
let savingLogo = false;

function configurationHeaders() {
    return {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${localStorage.getItem("access_token") || ""}`
    };
}

async function configurationRequest(path, options = {}) {
    const response = await fetch(`${CONFIGURATION_API_URL}${path}`, {
        ...options,
        headers: { ...configurationHeaders(), ...(options.headers || {}) }
    });
    const raw = await response.text();
    let data = null;
    if (raw) {
        try {
            data = JSON.parse(raw);
        } catch {
            data = raw;
        }
    }
    if (!response.ok) {
        const detail = typeof data === "object" && data !== null ? data.detail || data.message : data;
        throw new Error(typeof detail === "string" ? detail : "No fue posible completar la solicitud.");
    }
    return data;
}

function setConfigurationMessage(message = "", type = "") {
    configurationMessage.textContent = message;
    configurationMessage.className = `configuration-message ${type}`;
}

function showConfigurationState(state) {
    configurationLoading.hidden = state !== "loading";
    configurationRestricted.hidden = state !== "restricted";
    configurationEmpty.hidden = state !== "empty";
    configurationRetry.hidden = state !== "error";
    configurationForm.hidden = state !== "ready";
    systemConfigurationForm.hidden = !["ready", "empty"].includes(state);
}

function renderCompany(data) {
    company = data;
    document.getElementById("companyName").value = data.nombre || "";
    document.getElementById("companyNit").value = data.NIT || "";
    document.getElementById("companyAddress").value = data.direccion || "";
    document.getElementById("companyPhone").value = data.telefono || "";
    document.getElementById("companyEmail").value = data.correo || "";
    automaticPrint.checked = data.impresion_automatica ?? true;
    mainLogoPreview.src = data.logo_url || window.CabanaRoutes.withBasePath("/static/img/logo.png");
    setConfigurationEditing(false);
    showConfigurationState("ready");
}

function releaseLogoPreviewObjectUrl() {
    if (logoPreviewObjectUrl) {
        URL.revokeObjectURL(logoPreviewObjectUrl);
        logoPreviewObjectUrl = null;
    }
}

function setConfigurationEditing(value) {
    editing = value;
    companyInputs.forEach(input => { input.disabled = !value || saving; });
    automaticPrint.disabled = !value || saving;
    editConfiguration.hidden = value;
    cancelConfiguration.hidden = !value;
    saveConfiguration.hidden = !value;
}

function renderSystemConfiguration(data) {
    systemConfiguration = data;
    automaticTip.checked = data.propina;
    tipPercent.value = String(data.valor_propina);
    lowStockAlert.checked = data.alerta_bajo_stock;
    setSystemConfigurationEditing(false);
    systemConfigurationForm.hidden = false;
}

function setSystemConfigurationEditing(value) {
    editingSystemConfiguration = value;
    automaticTip.disabled = !value || savingSystemConfiguration;
    tipPercent.disabled = !value || savingSystemConfiguration || !automaticTip.checked;
    lowStockAlert.disabled = !value || savingSystemConfiguration;
    editSystemConfiguration.hidden = value;
    cancelSystemConfiguration.hidden = !value;
    saveSystemConfiguration.hidden = !value;
}

async function loadConfiguration() {
    if (!localStorage.getItem("access_token")) {
        window.CabanaRoutes.navigate("/");
        return;
    }

    showConfigurationState("loading");
    setConfigurationMessage();
    try {
        const user = await configurationRequest("/auth/me", { cache: "no-store" });
        if (user.role_name !== "Administrador") {
            showConfigurationState("restricted");
            return;
        }

        const [companies, settings] = await Promise.all([
            configurationRequest("/empresas/", { cache: "no-store" }),
            configurationRequest("/configuracion/", { cache: "no-store" })
        ]);
        if (Array.isArray(companies) && companies.length > 0) {
            renderCompany(companies[0]);
        } else {
            company = null;
            configurationForm.hidden = true;
            configurationEmpty.hidden = false;
        }
        renderSystemConfiguration(settings);
        showConfigurationState(Array.isArray(companies) && companies.length > 0 ? "ready" : "empty");
    } catch (error) {
        showConfigurationState("error");
        setConfigurationMessage(error.message || "No fue posible cargar la configuración.", "error");
    }
}

function cancelConfigurationEdit() {
    if (company) renderCompany(company);
}

function cancelSystemConfigurationEdit() {
    if (systemConfiguration) renderSystemConfiguration(systemConfiguration);
}

editConfiguration.addEventListener("click", () => setConfigurationEditing(true));
cancelConfiguration.addEventListener("click", cancelConfigurationEdit);
configurationRetry.addEventListener("click", loadConfiguration);
editSystemConfiguration.addEventListener("click", () => setSystemConfigurationEditing(true));
cancelSystemConfiguration.addEventListener("click", cancelSystemConfigurationEdit);
automaticTip.addEventListener("change", () => {
    if (editingSystemConfiguration) setSystemConfigurationEditing(true);
});

mainLogoFile.addEventListener("change", () => {
    const file = mainLogoFile.files[0];
    if (!file) return;

    if (!["image/png", "image/jpeg", "image/webp"].includes(file.type) || file.size > 5 * 1024 * 1024) {
        mainLogoFile.value = "";
        releaseLogoPreviewObjectUrl();
        mainLogoPreview.src = company.logo_url || window.CabanaRoutes.withBasePath("/static/img/logo.png");
        saveMainLogo.hidden = true;
        setConfigurationMessage("Selecciona una imagen PNG, JPG o WEBP que no supere los 5 MB.", "error");
        return;
    }

    releaseLogoPreviewObjectUrl();
    logoPreviewObjectUrl = URL.createObjectURL(file);
    mainLogoPreview.src = logoPreviewObjectUrl;
    saveMainLogo.hidden = false;
    setConfigurationMessage("Vista previa del nuevo logo. Guarda para aplicarlo.", "warning");
});

saveMainLogo.addEventListener("click", async () => {
    const file = mainLogoFile.files[0];
    if (!file || savingLogo) return;

    savingLogo = true;
    saveMainLogo.disabled = true;
    setConfigurationMessage("Subiendo logo...");
    try {
        const formData = new FormData();
        formData.append("file", file);
        const response = await fetch(`${CONFIGURATION_API_URL}/configuracion/logo`, {
            method: "POST",
            headers: { "Authorization": `Bearer ${localStorage.getItem("access_token") || ""}` },
            body: formData
        });
        const raw = await response.text();
        let data = null;
        if (raw) {
            try {
                data = JSON.parse(raw);
            } catch {
                data = raw;
            }
        }
        if (!response.ok) {
            const detail = typeof data === "object" && data !== null ? data.detail || data.message : data;
            throw new Error(typeof detail === "string" ? detail : "No fue posible guardar el logo.");
        }

        company.logo_url = data.logo_url;
        mainLogoPreview.src = data.logo_url;
        mainLogoFile.value = "";
        saveMainLogo.hidden = true;
        releaseLogoPreviewObjectUrl();
        setConfigurationMessage("Logo principal guardado correctamente.", "success");
    } catch (error) {
        setConfigurationMessage(error.message || "No fue posible guardar el logo.", "error");
    } finally {
        savingLogo = false;
        saveMainLogo.disabled = false;
    }
});

configurationForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (!company || saving) return;

    const data = Object.fromEntries(companyInputs.map(input => [input.name, input.value.trim()]));
    const missing = companyInputs.find(input => !data[input.name]);
    if (missing) {
        setConfigurationMessage(`Completa el campo "${missing.previousElementSibling.textContent}".`, "error");
        missing.focus();
        return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.correo)) {
        setConfigurationMessage("Ingresa un correo electrónico válido.", "error");
        document.getElementById("companyEmail").focus();
        return;
    }

    saving = true;
    saveConfiguration.disabled = true;
    setConfigurationEditing(true);
    setConfigurationMessage("Guardando configuración...");
    try {
        const updated = await configurationRequest(`/empresas/${encodeURIComponent(company.id)}`, {
            method: "PUT",
            body: JSON.stringify({
                ...data,
                impresion_automatica: automaticPrint.checked
            })
        });
        renderCompany(updated);
        setConfigurationMessage("Configuración guardada correctamente.", "success");
    } catch (error) {
        setConfigurationMessage(error.message || "No se pudo guardar la configuración.", "error");
    } finally {
        saving = false;
        saveConfiguration.disabled = false;
        if (editing) setConfigurationEditing(true);
    }
});

systemConfigurationForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (!systemConfiguration || savingSystemConfiguration) return;

    const percent = Number(tipPercent.value);
    if (!Number.isFinite(percent) || percent < 0 || percent > 100) {
        setConfigurationMessage("El porcentaje de propina debe estar entre 0 y 100.", "error");
        tipPercent.focus();
        return;
    }

    savingSystemConfiguration = true;
    saveSystemConfiguration.disabled = true;
    setSystemConfigurationEditing(true);
    setConfigurationMessage("Guardando preferencias...");
    try {
        const updated = await configurationRequest("/configuracion/", {
            method: "PUT",
            body: JSON.stringify({
                propina: automaticTip.checked,
                valor_propina: percent,
                alerta_bajo_stock: lowStockAlert.checked
            })
        });
        renderSystemConfiguration(updated);
        setConfigurationMessage("Preferencias guardadas correctamente.", "success");
    } catch (error) {
        setConfigurationMessage(error.message || "No se pudieron guardar las preferencias.", "error");
    } finally {
        savingSystemConfiguration = false;
        saveSystemConfiguration.disabled = false;
        if (editingSystemConfiguration) setSystemConfigurationEditing(true);
    }
});

loadConfiguration();
