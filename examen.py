from flask import Flask, render_template
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import plotly
import json
import qrcode
import matplotlib.pyplot as plt

app = Flask(__name__)

# ============================================================
# CONFIGURACIÓN DEL DOMINIO Y PARÁMETROS FÍSICOS
# ============================================================
def calcular_simulacion():
    N = 45
    xmin, xmax = -1, 1
    ymin, ymax = -1, 1
    zmin, zmax = -1, 1

    x = np.linspace(xmin, xmax, N)
    y = np.linspace(ymin, ymax, N)
    z = np.linspace(zmin, zmax, N)

    dx = (xmax - xmin) / (N - 1)
    dy = (ymax - ymin) / (N - 1)
    dz = (zmax - zmin) / (N - 1)
    dV = dx * dy * dz

    X, Y, Z = np.meshgrid(x, y, z, indexing='ij')

    # Permittividad
    eps_background = 2.0
    eps_defect = 8.0
    defect_center = np.array([0.3, -0.2, 0.1])
    defect_radius = 0.35

    dist = np.sqrt(
        (X - defect_center[0])**2 +
        (Y - defect_center[1])**2 +
        (Z - defect_center[2])**2
    )

    eps = eps_background * np.ones_like(X)
    eps[dist < defect_radius] = eps_defect

    # Campo eléctrico
    Ex = X
    Ey = -Y
    Ez = 0.5 * np.ones_like(Z)

    E2 = Ex**2 + Ey**2 + Ez**2

    # Densidad de energía
    w = 0.5 * eps * E2

    # Energía total
    W_total = np.sum(w) * dV

    # Crear figura Plotly
    fig = go.Figure(data=go.Isosurface(
        x=X.flatten(),
        y=Y.flatten(),
        z=Z.flatten(),
        value=w.flatten(),
        isomin=np.percentile(w, 55),
        isomax=np.percentile(w, 95),
        surface_count=6,
        caps=dict(x_show=False, y_show=False, z_show=False),
        colorbar=dict(title="w(x,y,z)")
    ))

    fig.update_layout(
        title="Mapa 3D de la densidad de energía electrostática w(x,y,z)",
        width=900,
        height=700,
        scene=dict(aspectmode="cube")
    )

    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    return graphJSON, W_total


# ============================================================
# RUTA PRINCIPAL
# ============================================================
@app.route("/")
def index():
    graph, energia = calcular_simulacion()
    return render_template("index.html", graphJSON=graph, energia=energia)


# ============================================================
# EJECUCIÓN
# ============================================================
if __name__ == "__main__":
    app.run(debug=True)


url = "https://eduardo6j5.github.io/proyecto-final/"

qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=8,
    border=4,
)
qr.add_data(url)
qr.make(fit=True)

img_qr = qr.make_image(fill_color="black", back_color="white")
img_qr.save("codigo_qr.png")

plt.figure("Código QR")
plt.imshow(img_qr, cmap="gray")
plt.axis("off")
plt.title("Escanea para abrir la página")
plt.show()    
