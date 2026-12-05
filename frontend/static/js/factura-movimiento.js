const MOVEMENT_RECEIPT_API_URL = window.CabanaRoutes.apiBaseUrl;
const receiptStatus = document.getElementById("receiptStatus");
const receiptPrintPageStyle = document.createElement("style");
document.head.appendChild(receiptPrintPageStyle);

function receiptMoney(value) {
	const amount = Number(value ?? 0);
	return new Intl.NumberFormat("es-CO", {
		style: "currency",
		currency: "COP",
		maximumFractionDigits: 0
	}).format(Number.isFinite(amount) ? amount : 0);
}

function receiptEscape(value) {
	return String(value ?? "")
		.replace(/&/g, "&amp;")
		.replace(/</g, "&lt;")
		.replace(/>/g, "&gt;")
		.replace(/"/g, "&quot;")
		.replace(/'/g, "&#39;");
}

async function receiptRequest(path) {
	const response = await fetch(`${MOVEMENT_RECEIPT_API_URL}${path}`, {
		headers: {
			"Authorization": `Bearer ${localStorage.getItem("access_token") || ""}`
		}
	});
	const data = await response.json();
	if (!response.ok) {
		throw new Error(data.detail || "No fue posible cargar el comprobante.");
	}
	return data;
}

function receiptDate(value) {
	if (!value) return "No registrada";
	const date = new Date(value);
	if (Number.isNaN(date.getTime())) return "No registrada";
	return date.toLocaleString("es-CO", {
		dateStyle: "short",
		timeStyle: "medium",
		timeZone: "America/Bogota"
	});
}

function renderMovementReceipt(data, companies) {
	const movement = data.movimiento;
	const company = Array.isArray(companies) ? companies[0] : null;
	const companyName = String(company?.nombre ?? "").trim();
	const companyDetails = company
		? [
			company.NIT && `NIT: ${company.NIT}`,
			company.direccion,
			company.telefono && `Tel: ${company.telefono}`,
			company.correo
		].filter(Boolean).join(" · ")
		: "";
	const items = data.consumos || [];
	const subtotal = items.reduce((sum, item) => sum + Number(item.subtotal || 0), 0);
	const discount = items.reduce((sum, item) => (
		sum + Number(item.descuento || 0) * Number(item.cantidad || 0)
	), 0);

	document.getElementById("companyName").textContent = companyName || "Comprobante de venta";
	document.getElementById("companyDetails").textContent = companyDetails;
	document.getElementById("receiptMovementId").textContent = `#${movement.id}`;
	document.getElementById("receiptDate").textContent = receiptDate(movement.fecha_hora);
	document.getElementById("receiptTable").textContent = data.nombre_mesa || (
		movement.id_mesa ? `Mesa / Barra ${movement.id_mesa}` : "No registrada"
	);
	document.getElementById("receiptPayment").textContent = movement.metodo || "No registrado";
	document.getElementById("receiptVoided").hidden = movement.estado !== false;
	document.getElementById("receiptItems").innerHTML = items.length
		? items.map(item => `
			<div class="receipt-item">
				<span>${Number(item.cantidad) || 1} x ${receiptEscape(item.nombre_producto || `Producto ${item.id_producto}`)}
					${item.notas ? `<small>${receiptEscape(item.notas)}</small>` : ""}
				</span>
				<strong>${receiptMoney(item.subtotal)}</strong>
			</div>
		`).join("")
		: `<p>Sin productos registrados</p>`;
	document.getElementById("receiptSubtotal").textContent = receiptMoney(subtotal + discount);
	document.getElementById("discountLine").hidden = discount <= 0;
	document.getElementById("receiptDiscount").textContent = `-${receiptMoney(discount)}`;
	document.getElementById("receiptTip").textContent = receiptMoney(movement.propina);
	document.getElementById("receiptDelivery").textContent = receiptMoney(movement.domicilio);
	document.getElementById("receiptTotal").textContent = receiptMoney(movement.total);
	document.getElementById("receipt").hidden = false;
	receiptStatus.hidden = true;
	document.getElementById("printReceipt").disabled = false;
}

async function loadMovementReceipt() {
	if (!localStorage.getItem("access_token")) {
		window.CabanaRoutes.navigate("/");
		return;
	}
	const movementId = new URLSearchParams(window.location.search).get("id");
	if (!movementId || !/^\d+$/.test(movementId) || Number(movementId) < 1) {
		receiptStatus.textContent = "El ID de factura no es válido.";
		return;
	}
	try {
		const [data, companies] = await Promise.all([
			receiptRequest(`/movimientos/${encodeURIComponent(movementId)}/comprobante`),
			receiptRequest("/empresas/")
		]);
		renderMovementReceipt(data, companies);
	} catch (error) {
		receiptStatus.textContent = error instanceof Error
			? error.message
			: "No fue posible cargar el comprobante.";
	}
}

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

loadMovementReceipt();
