from matplotlib.figure import Figure

COLORES = {"Adelia": "#F28E2B", "Barbijo": "#9B59B6", "Papua": "#1ABC9C"}


def figura_registros_por_isla(df):
    tabla = df.groupby(["isla", "especie"]).size().unstack(fill_value=0)
    fig = Figure(figsize=(6, 4.2), tight_layout=True)
    ax = fig.add_subplot(111)
    tabla.plot(kind="bar", ax=ax, rot=0, color=[COLORES[e] for e in tabla.columns], edgecolor="white")
    ax.set_title("Registros por isla y especie")
    ax.set_xlabel("Isla")
    ax.set_ylabel("Cantidad de registros")
    ax.legend(title="Especie", fontsize=9, title_fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    return fig


def figura_aleta_vs_masa(df):
    fig = Figure(figsize=(6, 4.2), tight_layout=True)
    ax = fig.add_subplot(111)
    for especie, grupo in df.groupby("especie"):
        ax.scatter(grupo["longitud_aleta_mm"], grupo["masa_corporal_g"], s=22, alpha=0.75,
                   color=COLORES[especie], label=especie)
    ax.set_title("Aleta y masa corporal")
    ax.set_xlabel("Longitud de la aleta (mm)")
    ax.set_ylabel("Masa corporal (g)")
    ax.legend(title="Especie", loc="lower right", fontsize=9, title_fontsize=10)
    ax.grid(alpha=0.3)
    return fig


def figura_masa_por_sexo(df):
    tabla = df.groupby(["especie", "sexo"])["masa_corporal_g"].mean().unstack()
    fig = Figure(figsize=(6, 4.2), tight_layout=True)
    ax = fig.add_subplot(111)
    tabla.plot(kind="bar", ax=ax, rot=0, color=["#E4572E", "#2E86AB"], edgecolor="white")
    ax.set_title("Masa promedio por especie y sexo")
    ax.set_xlabel("Especie")
    ax.set_ylabel("Masa promedio (g)")
    ax.legend(title="Sexo", fontsize=9, title_fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    return fig
