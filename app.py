# app.py
# Capa 3 (Vista Web): Sistema de Ventas con Streamlit
import streamlit as st
from servicios import db
from modelos import Producto, Cliente, Vendedor, Factura, DetalleVenta

# Configuración de la página
st.set_page_config(page_title="Sistema de Ventas", page_icon="🏪", layout="wide")
TASA_COMISION = 0.05  # 5% de comisión

# Inicializamos el carrito en la memoria de la sesión web
if "carrito" not in st.session_state:
    st.session_state.carrito = []

# ==========================================
# MENÚ LATERAL (NAVEGACIÓN)
# ==========================================
st.sidebar.title("🏪 Sistema de Ventas")
opcion = st.sidebar.radio(
    "Menú Principal",
    [
        "📦 Productos e Inventario",
        "👥 Clientes",
        "🧑‍💼 Vendedores",
        "🛒 Realizar Venta",
        "🧾 Facturas y Detalles",
        "💰 Comisiones",
        "📊 Reportes",
    ],
)



# ==========================================
# 1. PRODUCTOS E INVENTARIO (Ver, Crear, Modificar)
# ==========================================
if opcion == "📦 Productos e Inventario":
    st.header("📦 Gestión de Productos e Inventario")
    tab1, tab2, tab3 = st.tabs(["📋 Ver Inventario", "➕ Registrar Producto", "✏️ Modificar Nombre"])

    with tab1:
        productos = db.table("productos").select("*").execute().data
        if productos:
            st.dataframe(productos, use_container_width=True)
        else:
            st.info("No hay productos registrados aún.")

    with tab2:
        with st.form("form_producto", clear_on_submit=True):
            id_p = st.text_input("ID Producto (Ej. P001)")
            nom = st.text_input("Nombre del producto")
            pre = st.number_input("Precio S/", min_value=0.01, step=0.50)
            stk = st.number_input("Stock inicial", min_value=0, step=1)
            if st.form_submit_button("Guardar Producto"):
                if not id_p.strip() or not nom.strip():
                    st.warning("Completa el ID y el nombre.")
                else:
                    try:
                        nuevo = Producto(id_p.strip(), nom.strip(), pre, int(stk))
                        db.table("productos").insert(nuevo.to_dict()).execute()
                        st.success(f"✅ Producto '{nom}' guardado en Supabase.")
                    except Exception as e:
                        st.error(f"❌ Error (¿ID repetido?): {e}")

    with tab3:
        productos = db.table("productos").select("*").execute().data
        if not productos:
            st.info("No hay productos para modificar.")
        else:
            opciones_prod = {f"[{p['id_prod']}] {p['nombre']}": p for p in productos}
            elegido = st.selectbox("Selecciona el producto a modificar", list(opciones_prod.keys()))
            prod_sel = opciones_prod[elegido]

            nuevo_nombre = st.text_input("Nuevo nombre", value=prod_sel["nombre"])
            if st.button("Actualizar Nombre"):
                if nuevo_nombre.strip():
                    try:
                        db.table("productos").update({"nombre": nuevo_nombre.strip()}).eq("id_prod", prod_sel["id_prod"]).execute()
                        st.success(f"✅ Nombre actualizado a '{nuevo_nombre}'.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error al actualizar: {e}")

# ==========================================
# 2. CLIENTES
# ==========================================
elif opcion == "👥 Clientes":
    st.header("👥 Gestión de Clientes")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("➕ Registrar Cliente")
        with st.form("form_cliente", clear_on_submit=True):
            dni = st.text_input("DNI del cliente")
            nom = st.text_input("Nombre completo")
            tipo = st.selectbox("Tipo de cliente", ["Regular", "VIP"])
            if st.form_submit_button("Guardar Cliente"):
                if not dni.strip() or not nom.strip():
                    st.warning("Completa el DNI y el nombre.")
                else:
                    try:
                        nuevo = Cliente(dni.strip(), nom.strip(), tipo)
                        db.table("clientes").insert(nuevo.to_dict()).execute()
                        st.success("✅ Cliente registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿DNI repetido?): {e}")

    with col2:
        st.subheader("📋 Lista de Clientes")
        clientes = db.table("clientes").select("*").execute().data
        if clientes:
            st.dataframe(clientes, use_container_width=True)
        else:
            st.info("No hay clientes registrados.")

# ==========================================
# 3. VENDEDORES
# ==========================================
elif opcion == "🧑‍💼 Vendedores":
    st.header("🧑‍💼 Gestión de Vendedores")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("➕ Registrar Vendedor")
        with st.form("form_vendedor", clear_on_submit=True):
            id_v = st.text_input("ID Vendedor (Ej. V01)")
            nom = st.text_input("Nombre completo")
            turno = st.selectbox("Turno", ["Mañana", "Tarde", "Noche"])
            if st.form_submit_button("Guardar Vendedor"):
                if not id_v.strip() or not nom.strip():
                    st.warning("Completa el ID y el nombre.")
                else:
                    try:
                        nuevo = Vendedor(id_v.strip(), nom.strip(), turno)
                        db.table("vendedores").insert(nuevo.to_dict()).execute()
                        st.success("✅ Vendedor registrado.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error (¿ID repetido?): {e}")

    with col2:
        st.subheader("📋 Lista de Vendedores")
        vendedores = db.table("vendedores").select("*").execute().data
        if vendedores:
            st.dataframe(vendedores, use_container_width=True)
        else:
            st.info("No hay vendedores registrados.")

# ==========================================
# 4. REALIZAR VENTA (Factura + Detalle + Stock)
# ==========================================
elif opcion == "🛒 Realizar Venta":
    st.header("🛒 Registrar Nueva Venta")

    clientes = db.table("clientes").select("*").execute().data
    vendedores = db.table("vendedores").select("*").execute().data
    productos = db.table("productos").select("*").gt("stock", 0).execute().data

    if not clientes or not vendedores or not productos:
        st.warning("⚠️ Necesitas al menos 1 cliente, 1 vendedor y 1 producto con stock para vender.")
    else:
        # Datos de cabecera
        c1, c2, c3 = st.columns(3)
        with c1:
            nro_factura = st.text_input("N° de Factura (Ej. F001)")
        with c2:
            map_cli = {f"{c['nombre']} ({c['dni']})": c for c in clientes}
            cli_sel = map_cli[st.selectbox("Cliente", list(map_cli.keys()))]
        with c3:
            map_vend = {f"{v['nombre']} ({v['id_vendedor']})": v for v in vendedores}
            vend_sel = map_vend[st.selectbox("Vendedor", list(map_vend.keys()))]

        st.divider()
        st.subheader("➕ Agregar productos al carrito")

        # Calcular stock restante considerando lo que ya está en el carrito
        en_carrito = {}
        for item in st.session_state.carrito:
            en_carrito[item["id_prod"]] = en_carrito.get(item["id_prod"], 0) + item["cantidad"]

        disponibles = []
        for p in productos:
            restante = p["stock"] - en_carrito.get(p["id_prod"], 0)
            if restante > 0:
                p_copia = p.copy()
                p_copia["stock_disponible"] = restante
                disponibles.append(p_copia)

        if disponibles:
            col_p, col_cant, col_btn = st.columns([3, 1, 1])
            with col_p:
                map_prod = {
                    f"{p['nombre']} - S/{float(p['precio']):.2f} (Disp: {p['stock_disponible']})": p
                    for p in disponibles
                }
                prod_sel = map_prod[st.selectbox("Producto", list(map_prod.keys()))]
            with col_cant:
                cant = st.number_input("Cantidad", min_value=1, max_value=int(prod_sel["stock_disponible"]), step=1)
            with col_btn:
                st.write("")
                st.write("")
                if st.button("Agregar al carrito"):
                    subtotal = round(float(prod_sel["precio"]) * cant, 2)
                    st.session_state.carrito.append({
                        "id_prod": prod_sel["id_prod"],
                        "nombre": prod_sel["nombre"],
                        "precio": float(prod_sel["precio"]),
                        "cantidad": int(cant),
                        "subtotal": subtotal,
                        "stock_db": int(prod_sel["stock"]),
                    })
                    st.rerun()
        else:
            st.info("No quedan más productos con stock disponible.")

        # Mostrar carrito actual
        if st.session_state.carrito:
            st.subheader("🧾 Detalle de la Venta")
            st.dataframe(
                [{"Producto": i["nombre"], "Precio S/": i["precio"], "Cantidad": i["cantidad"], "Subtotal S/": i["subtotal"]}
                 for i in st.session_state.carrito],
                use_container_width=True,
            )

            total_venta = round(sum(i["subtotal"] for i in st.session_state.carrito), 2)
            comision_venta = round(total_venta * TASA_COMISION, 2)

            m1, m2 = st.columns(2)
            m1.metric("TOTAL A PAGAR", f"S/ {total_venta:.2f}")
            m2.metric(f"Comisión Vendedor ({int(TASA_COMISION*100)}%)", f"S/ {comision_venta:.2f}")

            b1, b2 = st.columns(2)
            with b1:
                if st.button("✅ Confirmar y Guardar Venta", type="primary"):
                    if not nro_factura.strip():
                        st.warning("Ingresa un Número de Factura antes de guardar.")
                    else:
                        try:
                            # 1. Guardar Factura
                            nueva_fac = Factura(nro_factura.strip(), cli_sel["dni"], vend_sel["id_vendedor"], total_venta)
                            db.table("facturas").insert(nueva_fac.to_dict()).execute()

                            # 2. Guardar Detalles y actualizar stock
                            stock_descontado = {}
                            for item in st.session_state.carrito:
                                det = DetalleVenta(nro_factura.strip(), item["id_prod"], item["cantidad"], item["subtotal"])
                                db.table("detalle_venta").insert(det.to_dict()).execute()
                                stock_descontado[item["id_prod"]] = stock_descontado.get(item["id_prod"], item["stock_db"]) - item["cantidad"]

                            for id_p, nuevo_stk in stock_descontado.items():
                                db.table("productos").update({"stock": nuevo_stk}).eq("id_prod", id_p).execute()

                            # 3. Actualizar ventas acumuladas del vendedor
                            acum = float(vend_sel.get("ventas_acumuladas") or 0.0)
                            db.table("vendedores").update({"ventas_acumuladas": round(acum + total_venta, 2)}).eq("id_vendedor", vend_sel["id_vendedor"]).execute()

                            st.session_state.carrito = []
                            st.success(f"🎉 Factura {nro_factura} registrada exitosamente.")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Error al registrar la venta: {e}")

            with b2:
                if st.button("🗑️ Vaciar Carrito"):
                    st.session_state.carrito = []
                    st.rerun()

# ==========================================
# 5. FACTURAS Y DETALLES
# ==========================================
elif opcion == "🧾 Facturas y Detalles":
    st.header("🧾 Consulta de Facturas y Detalles")
    facturas = db.table("facturas").select("*").execute().data

    if not facturas:
        st.info("No hay facturas registradas aún.")
    else:
        map_fac = {
            f"Factura {f['nro_factura']} | Cliente: {f['dni_cliente']} | Total: S/{float(f['total']):.2f}": f
            for f in facturas
        }
        fac_sel = map_fac[st.selectbox("Selecciona una factura", list(map_fac.keys()))]

        detalles = db.table("detalle_venta").select("*").eq("nro_factura", fac_sel["nro_factura"]).execute().data
        productos = db.table("productos").select("id_prod, nombre").execute().data
        mapa_nombres = {p["id_prod"]: p["nombre"] for p in productos}

        c1, c2, c3 = st.columns(3)
        c1.metric("N° Factura", fac_sel["nro_factura"])
        c2.metric("Cliente DNI", fac_sel["dni_cliente"])
        c3.metric("Total Factura", f"S/ {float(fac_sel['total']):.2f}")

        if detalles:
            tabla_det = [
                {
                    "ID Producto": d["id_prod"],
                    "Producto": mapa_nombres.get(d["id_prod"], d["id_prod"]),
                    "Cantidad": d["cantidad"],
                    "Subtotal S/": float(d["subtotal"]),
                }
                for d in detalles
            ]
            st.dataframe(tabla_det, use_container_width=True)
        else:
            st.warning("Esta factura no tiene detalles registrados.")

# ==========================================
# 6. COMISIONES DE VENDEDORES
# ==========================================
elif opcion == "💰 Comisiones":
    st.header(f"💰 Reporte de Comisiones ({int(TASA_COMISION * 100)}%)")
    vendedores = db.table("vendedores").select("*").execute().data

    if not vendedores:
        st.info("No hay vendedores registrados.")
    else:
        tabla_com = []
        total_ventas = 0.0
        total_comisiones = 0.0

        for v in vendedores:
            ventas = float(v.get("ventas_acumuladas") or 0.0)
            comision = round(ventas * TASA_COMISION, 2)
            total_ventas += ventas
            total_comisiones += comision
            tabla_com.append({
                "ID": v["id_vendedor"],
                "Vendedor": v["nombre"],
                "Turno": v["turno"],
                "Ventas Acumuladas (S/)": ventas,
                f"Comisión {int(TASA_COMISION*100)}% (S/)": comision,
            })

        m1, m2 = st.columns(2)
        m1.metric("Total Ventas Globales", f"S/ {total_ventas:.2f}")
        m2.metric("Total Comisiones a Pagar", f"S/ {total_comisiones:.2f}")

        st.dataframe(tabla_com, use_container_width=True)

    # ==========================================
# 7. REPORTES GERENCIALES Y ANALÍTICA
# ==========================================
elif opcion == "📊 Reportes":
    st.header("📊 Reportes del Sistema de Ventas")

    facturas = db.table("facturas").select("*").execute().data
    detalles = db.table("detalle_venta").select("*").execute().data
    productos = db.table("productos").select("*").execute().data
    vendedores = db.table("vendedores").select("*").execute().data

    if not facturas:
        st.info("Aún no hay ventas registradas para generar reportes.")
    else:
        # 1. Métricas principales (KPIs)
        total_ingresos = round(sum(float(f["total"]) for f in facturas), 2)
        total_facturas = len(facturas)
        ticket_promedio = round(total_ingresos / total_facturas, 2)
        total_comisiones = round(total_ingresos * TASA_COMISION, 2)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Ingresos Totales", f"S/ {total_ingresos:.2f}")
        k2.metric("Facturas Emitidas", total_facturas)
        k3.metric("Ticket Promedio", f"S/ {ticket_promedio:.2f}")
        k4.metric(f"Comisiones ({int(TASA_COMISION*100)}%)", f"S/ {total_comisiones:.2f}")

        st.divider()

        # 2. Ventas por Vendedor (Tabla + Gráfico)
        st.subheader("🧑‍💼 Ventas y Comisiones por Vendedor")
        mapa_vend = {v["id_vendedor"]: v["nombre"] for v in vendedores}
        ventas_por_vend = {}

        for f in facturas:
            id_v = f["id_vendedor"]
            nombre_v = mapa_vend.get(id_v, id_v)
            ventas_por_vend[nombre_v] = round(ventas_por_vend.get(nombre_v, 0.0) + float(f["total"]), 2)

        reporte_vendedores = [
            {
                "Vendedor": nombre,
                "Ventas (S/)": monto,
                "Comisión (S/)": round(monto * TASA_COMISION, 2),
            }
            for nombre, monto in sorted(ventas_por_vend.items(), key=lambda x: x[1], reverse=True)
        ]

        col_t1, col_g1 = st.columns([1.2, 1])
        with col_t1:
            st.dataframe(reporte_vendedores, use_container_width=True)
        with col_g1:
            datos_grafico = {fila["Vendedor"]: fila["Ventas (S/)"] for fila in reporte_vendedores}
            st.bar_chart(datos_grafico)

        st.divider()

        # 3. Productos más vendidos
        st.subheader("📦 Productos Más Vendidos")
        mapa_prod = {p["id_prod"]: p["nombre"] for p in productos}
        resumen_prod = {}

        for d in detalles:
            id_p = d["id_prod"]
            if id_p not in resumen_prod:
                resumen_prod[id_p] = {
                    "ID Producto": id_p,
                    "Producto": mapa_prod.get(id_p, id_p),
                    "Unidades Vendidas": 0,
                    "Total Vendido (S/)": 0.0,
                }
            resumen_prod[id_p]["Unidades Vendidas"] += int(d["cantidad"])
            resumen_prod[id_p]["Total Vendido (S/)"] = round(
                resumen_prod[id_p]["Total Vendido (S/)"] + float(d["subtotal"]), 2
            )

        ranking_productos = sorted(
            resumen_prod.values(), key=lambda x: x["Total Vendido (S/)"], reverse=True
        )

        if ranking_productos:
            st.dataframe(ranking_productos, use_container_width=True)

            # 4. Descarga rápida en CSV
            encabezados = "ID Producto,Producto,Unidades Vendidas,Total Vendido (S/)\n"
            filas_csv = "\n".join(
                f"{r['ID Producto']},{r['Producto']},{r['Unidades Vendidas']},{r['Total Vendido (S/)']:.2f}"
                for r in ranking_productos
            )
            st.download_button(
                label="⬇️ Descargar Reporte de Productos (CSV)",
                data=encabezados + filas_csv,
                file_name="reporte_productos_vendidos.csv",
                mime="text/csv",
            )
        else:
            st.info("No hay detalles de venta registrados.")