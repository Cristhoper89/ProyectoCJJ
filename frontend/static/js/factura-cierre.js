const RECEIPT_API_URL = window.CabanaRoutes.apiBaseUrl;

function receiptMoney(value) {
	if (value === null || value === undefined || value === "") return "No disponible";
	const amount = Number(value ?? 0);
	if (!Number.isFinite(amount)) return "No disponible";
	return new Intl.NumberFormat("es-CO", {
		style: "currency",
		currency: "COP",
		maximumFractionDigits: 0
	}).format(amount);
}

function receiptHeaders() {
	return {
		"Content-Type": "application/json",
		"Authorization": `Bearer ${localStorage.getItem("access_token") || ""}`
	};
}

async function receiptRequest(path) {
	const response = await fetch(`${RECEIPT_API_URL}${path}`, {headers: receiptHeaders()});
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
		throw new Error(typeof detail === "string" ? detail : "No fue posible cargar el comprobante.");
	}
	return data;
}

function receiptDate(value) {
	if (!value) return null;
	const raw = String(value);
	if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
		const [year, month, day] = raw.split("-");
		return {text: `${day}/${month}/${year}`, hasTime: false};
	}
	const parsed = new Date(raw);
	if (Number.isNaN(parsed.getTime())) return null;
	return {
		text: new Intl.DateTimeFormat("es-CO", {
			dateStyle: "short",
			timeStyle: "medium",
			timeZone: "America/Bogota"
		}).format(parsed),
		hasTime: true
	};
}

function companyDetail(value) {
	const text = String(value ?? "").trim();
	const normalized = text.toLocaleLowerCase("es-CO");
	if (!text || ["nit", "direccion", "dirección", "telefono", "teléfono", "correo"].includes(normalized)) {
		return null;
	}
	if (/@example\.(com|net|org)$/i.test(text)) return null;
	return text;
}

function renderReceipt(report, companies) {
	const company = Array.isArray(companies) ? companies[0] : null;
	const box = report.caja;
	const openedAt = receiptDate(box.fecha_apertura || box.fecha);
	const closedAt = receiptDate(box.fecha_cierre);
	const printedAt = new Intl.DateTimeFormat("es-CO", {
		dateStyle: "short",
		timeStyle: "medium",
		timeZone: "America/Bogota"
	}).format(new Date());
	const companyName = companyDetail(company && company.nombre);
	const businessDetails = company
		? [
			companyDetail(company.NIT) && `NIT: ${companyDetail(company.NIT)}`,
			companyDetail(company.direccion),
			companyDetail(company.telefono),
			companyDetail(company.correo)
		]
			.filter(Boolean)
			.join(" · ")
		: "";
	const operator = report.usuario_cierre;
	const operatorName = operator
		? [operator.nombre || operator.username, operator.email].filter(Boolean).join(" · ")
		: null;

	document.getElementById("companyName").textContent = companyName || "Comprobante de cierre de caja";
	document.getElementById("companyDetails").textContent = businessDetails;
	document.getElementById("receiptCashId").textContent = String(box.id);
	document.getElementById("receiptOpenedAt").textContent = openedAt ? openedAt.text : "No registrado";
	document.getElementById("receiptClosedAt").textContent = closedAt ? closedAt.text : "No registrado";
	document.getElementById("receiptPrintedAt").textContent = printedAt;
	document.getElementById("receiptOperator").textContent = operatorName || "No registrado";
	document.getElementById("receiptOpening").textContent = receiptMoney(box.balance_inicial);
	document.getElementById("receiptCashSales").textContent = receiptMoney(report.venta_efectivo);
	document.getElementById("receiptCardSales").textContent = receiptMoney(report.venta_tarjeta);
	document.getElementById("receiptTransferSales").textContent = receiptMoney(report.venta_transferencia);
	document.getElementById("receiptSales").textContent = receiptMoney(report.ventas);
	document.getElementById("receiptTips").textContent = receiptMoney(report.propinas);
	document.getElementById("receiptOtherTips").textContent = receiptMoney(0);
	document.getElementById("receiptDomicilios").textContent = report.domicilios === null
		? "No registrado"
		: receiptMoney(report.domicilios);
	document.getElementById("receiptDiscounts").textContent = receiptMoney(report.descuentos);
	document.getElementById("receiptExpenses").textContent = receiptMoney(report.gastos);
	document.getElementById("receiptBalance").textContent = receiptMoney(report.balance_final);
	document.getElementById("receiptFirstInvoice").textContent = report.factura_inicial ?? "No registrado";
	document.getElementById("receiptLastInvoice").textContent = report.factura_final ?? "No registrado";

	document.getElementById("receipt").hidden = false;
	document.getElementById("receiptStatus").hidden = true;
	document.getElementById("printReceipt").disabled = false;
}

async function loadReceipt() {
	if (!localStorage.getItem("access_token")) {
		window.CabanaRoutes.navigate("/");
		return;
	}
	const cajaId = new URLSearchParams(window.location.search).get("id");
	if (!cajaId || !/^\d+$/.test(cajaId)) {
		document.getElementById("receiptStatus").textContent = "El ID de caja no es válido.";
		return;
	}
	try {
		const [report, companies] = await Promise.all([
			receiptRequest(`/cajas/${encodeURIComponent(cajaId)}/comprobante`),
			receiptRequest("/empresas/")
		]);
		renderReceipt(report, companies);
	} catch (error) {
		document.getElementById("receiptStatus").textContent = error instanceof Error
			? error.message
			: "No fue posible cargar el comprobante.";
	}
}

const receiptPrintPageStyle = document.createElement("style");
document.head.appendChild(receiptPrintPageStyle);

document.getElementById("printReceipt").addEventListener("click", () => {
	const receipt = document.getElementById("receipt");
	receipt.classList.add("receipt-print-measure");
	const contentHeightMm = receipt.getBoundingClientRect().height * 25.4 / 96;
	receipt.classList.remove("receipt-print-measure");

	const pageHeightMm = Math.ceil(contentHeightMm + 8);
	receiptPrintPageStyle.textContent = `@media print { @page { size: 80mm ${pageHeightMm}mm; margin: 4mm; } }`;
	window.print();
});

window.addEventListener("afterprint", () => {
	receiptPrintPageStyle.textContent = "";
});

loadReceipt();
