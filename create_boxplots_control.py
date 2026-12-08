def create_boxplots_control(var, data):
    import matplotlib.pyplot as plt
    import seaborn as sns
    import pandas as pd

    # -----------------------------
    # Data preparation
    # -----------------------------
    data = data.copy()
    # Normaliza los nombres: quita espacios dobles y espacios al inicio/final.
    # Asi "Clarisia  racemosa" y "Clarisia racemosa" se tratan igual.
    data["name"] = data["name"].astype(str).str.split().str.join(" ")
    data["Sub"] = data["Sub"].astype(str).str.strip()

    df_long = pd.melt(
        data,
        id_vars=["name", "Sub", "elevation_m"],
        value_vars=[var],
        var_name="variable",
        value_name="valor"
    )

    orden = ["C", "N", "P", "NP"]
    df_long["Sub"] = pd.Categorical(df_long["Sub"], categories=orden, ordered=True)

    # -----------------------------
    # FIXED ORDER OF 6 PANELS (nombres con UN solo espacio)
    # -----------------------------
    final_order = [
        "Pouteria torta",          # 1000
        "Clarisia racemosa",       # 1000
        "Myrcia sp nov",           # 2000
        "Alchornea lojaensis",     # 2000
        "Hedyosmun purpurascens",  # 3000
        "Weinmania loxensis"       # 3000
    ]

    # Aviso si alguna especie no aparece en los datos
    faltan = set(final_order) - set(df_long["name"].unique())
    if faltan:
        print(f"Aviso: estas especies no estan en los datos: {faltan}")
        print(f"Nombres en los datos: {sorted(df_long['name'].unique())}")

    df_long["name"] = pd.Categorical(df_long["name"], categories=final_order, ordered=True)

    # -----------------------------
    # Color palette
    # -----------------------------
    palette_Sub = {
        "C": "#F5ECEC",
        "N": "#4619eb",
        "P": "#F55757FF",
        "NP": "#7A7676",
    }

    sns.set(style="whitegrid")

    # -----------------------------
    # 6 AXES (1 x 6)
    # -----------------------------
    fig, axes = plt.subplots(1, 6, figsize=(10, 4.5), sharey=True, sharex=True,
                             gridspec_kw={'wspace': 0.025, 'hspace': 0.05})
    axes = axes.flatten()

    # -----------------------------
    # PLOT EACH SPECIES
    # -----------------------------
    for i, sp in enumerate(final_order):
        ax = axes[i]
        subdf = df_long[df_long["name"] == sp]

        # Si no hay datos para esta especie, deja el panel vacio en vez de fallar
        if subdf.empty or subdf["valor"].dropna().empty:
            ax.set_title(f"$\\it{{{sp.replace(' ', '.')}}}$", fontsize=10, loc="left")
            ax.text(0.5, 0.5, "sin datos", transform=ax.transAxes,
                    ha="center", va="center", fontsize=9, color="gray")
            ax.set_xlabel("")
            continue

        sns.boxplot(
            data=subdf,
            x="Sub", y="valor",
            color=".9",
            linecolor="black", linewidth=.85,
            showmeans=True,
            meanprops={"marker": "s",
                       "markerfacecolor": "black",
                       "markeredgecolor": "black",
                       "markersize": "4"},
            width=0.65,
            fliersize=0,
            ax=ax
        )

        sns.swarmplot(
            data=subdf,
            x="Sub", y="valor",
            hue="Sub", palette=palette_Sub, legend=False,
            linewidth=1, edgecolor="gray",
            size=5,
            ax=ax,
        )

        # Mean control
        control_mean = subdf[subdf["Sub"] == "C"]["valor"].mean()
        if not pd.isna(control_mean):
            ax.axhline(control_mean, linestyle="--", color="black", linewidth=1)

        # Italic species name
        formatted_name = sp.replace(' ', '.')
        ax.set_title(f"$\\it{{{formatted_name}}}$", fontsize=10, loc="left")

        # Elevation box (sale de la columna elevation_m de tus datos)
        elev = subdf["elevation_m"].dropna().iloc[0]
        ax.text(
            0.95, 1.25, f"{int(elev)} m",
            transform=ax.transAxes,
            ha="right", va="top",
            fontsize=10,
            bbox=dict(facecolor="white", edgecolor="black"),
            clip_on=False
        )

        ax.set_xlabel("")

    # -----------------------------
    # LABELS
    # -----------------------------
    fig.supxlabel("Treatment", fontsize=13)
    fig.supylabel(var, fontsize=13)

    fig.tight_layout()
    return fig
