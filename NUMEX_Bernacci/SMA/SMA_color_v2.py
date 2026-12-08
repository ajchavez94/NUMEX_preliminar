# -*- coding: utf-8 -*-
"""
SMA_todo.py
===========
Figura de 3 paneles (SLA, LNC, LPC) contra iWUE, con las rectas SMA de cada
especie en los tres paneles (tabla Table_SMA_iWUE_Bernacchi).

  - Puntos:  forma = tratamiento (rombo Control, círculo N, cuadrado P,
             triángulo N + P), relleno = elevación.
  - Rectas SMA:
        continua  -> p < 0.05 (significativa)
        a trazos  -> p >= 0.05 (no significativa)
        color     -> una familia de color por elevación (azules 1000 m,
                     naranjas 2000 m, verdes 3000 m); tono oscuro / claro
                     para las dos especies de cada elevación.
  - Debajo de la figura, una tabla-leyenda: una fila por especie y una
    columna por panel (A, B, C) con su ecuación, R² y p.

ACCESIBILIDAD
  * Paleta de rectas validada para daltonismo (protanopia, deuteranopia,
    tritanopia): todas las parejas de colores se distinguen entre sí.
  * La significancia se codifica con el tipo de línea, no con el color.
  * Cada ecuación está en la misma fila que el nombre de su especie, así que
    la especie se identifica por posición, no solo por color.
  * El tratamiento se codifica con la forma, así que se lee también en
    blanco y negro.
  * Halo blanco alrededor de las rectas.
  * Figura a 180 mm de ancho (doble columna) con textos >= 8 pt a ese tamaño.
  * Guarda PDF/SVG (texto editable) y PNG a 600 dpi, e imprime un borrador de
    texto alternativo (alt text).

LO QUE TIENES QUE REVISAR TÚ (marcado con  >>> EDITAR <<<)
  1. Qué especie está en qué elevación (ESPECIES).
  2. El rango X de cada recta (RANGOS).
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


# =====================================================================
# 1. ESPECIES Y ELEVACIÓN
# =====================================================================
# >>> EDITAR <<<  La tabla no indica la elevación. He supuesto el orden de la
#                 tabla (dos especies por elevación). CORRÍGELO si no es así.
#                 El orden de esta lista es el orden de las filas de la leyenda.
#
# Cada fila: (clave, name_1, name_2, elevación)
#   clave  : la que se usa en SMA y RANGOS (no la cambies salvo que la
#            cambies también allí)
#   name_1 : solo el género            -> 'Pouteria'
#   name_2 : nombre abreviado completo -> 'P. torta'
ESPECIES = [
    ('P. torta',        'Pouteria',   'P. torta',        1000),
    ('C. racemosa',     'Clarisia',   'C. racemosa',     1000),
    ('A. lojaensis',    'Alchornea',  'A. lojaensis',    2000),
    ('Myrcia sp. nov.', 'Myrcia',     'Myrcia sp. nov.', 2000),
    ('H. purpurascens', 'Hedyosmum',  'H. purpurascens', 3000),
    ('W. loxensis',     'Weinmannia', 'W. loxensis',     3000),
]
ELEV = {clave: elev for clave, _, _, elev in ESPECIES}

# >>> EDITAR <<<  Formato de los nombres en la tabla y en el alt text:
#                 'name_1' = solo género  |  'name_2' = nombre abreviado
FORMATO_NOMBRE = 'name_2'


# =====================================================================
# 2. RESULTADOS SMA  (y = iWUE, x = rasgo;  y = intercept + slope · x)
# =====================================================================
# Cada fila: especie: (slope, intercept, R2, p_numérico, p_texto)
#   p_numérico decide continua/trazos; p_texto es lo que se escribe.
SMA = {
    'SLA': {
        'P. torta':        (-1.08, 116,   0.46, 0.0005, '< 0.001'),
        'C. racemosa':     (-1.05, 146,   0.25, 0.094,  '= 0.094'),
        'A. lojaensis':    (-3.58, 219,   0.24, 0.001,  '= 0.001'),
        'Myrcia sp. nov.': (-3.49, 205,   0.51, 0.0005, '< 0.001'),
        'H. purpurascens': (-1.74, 213,   0.25, 0.020,  '= 0.020'),
        'W. loxensis':     (-1.74, 197,   0.26, 0.031,  '= 0.031'),
    },
    'LNC': {
        'P. torta':        (-9.08, 176,   0.07, 0.130,  '= 0.130'),
        'C. racemosa':     (-3.53, 113,   0.05, 0.468,  '= 0.468'),
        'A. lojaensis':    ( 8.25, -7.7,  0.01, 0.443,  '= 0.443'),
        'Myrcia sp. nov.': (-9.58, 168,   0.02, 0.322,  '= 0.322'),
        'H. purpurascens': ( 8.59, -44,   0.11, 0.138,  '= 0.138'),
        'W. loxensis':     ( 7.34, -5.77, 0.06, 0.315,  '= 0.315'),
    },
    'LPC': {
        'P. torta':        (-80.7, 86.3,  0.12, 0.056,  '= 0.056'),
        'C. racemosa':     ( 55.8, -18.1, 0.19, 0.151,  '= 0.151'),
        'A. lojaensis':    (-43,   134,   0.00, 0.899,  '= 0.899'),
        'Myrcia sp. nov.': ( 17.9, 65.2,  0.01, 0.464,  '= 0.464'),
        'H. purpurascens': (-60.8, 157,   0.00, 0.857,  '= 0.857'),
        'W. loxensis':     (-19.5, 92.7,  0.15, 0.110,  '= 0.110'),
    },
}

# =====================================================================
# 3. RANGO X DE CADA RECTA
# =====================================================================
# >>> EDITAR <<<  (x_min, x_max) en unidades del rasgo. None = automático
#                 (rango de los datos de esa elevación en ese rasgo).
#                 Lo ideal es poner el rango observado de cada especie.
RANGOS = {
    'SLA': {
        'P. torta':        (None, None),
        'C. racemosa':     (None, None),
        'A. lojaensis':    (None, None),
        'Myrcia sp. nov.': (None, None),
        'H. purpurascens': (None, None),
        'W. loxensis':     (None, None),
    },
    'LNC': {
        'P. torta':        (None, None),
        'C. racemosa':     (None, None),
        'A. lojaensis':    (None, None),
        'Myrcia sp. nov.': (None, None),
        'H. purpurascens': (None, None),
        'W. loxensis':     (None, None),
    },
    'LPC': {
        'P. torta':        (None, None),
        'C. racemosa':     (None, None),
        'A. lojaensis':    (None, None),
        'Myrcia sp. nov.': (None, None),
        'H. purpurascens': (None, None),
        'W. loxensis':     (None, None),
    },
}

# Para quitar las rectas de un panel, quítalo de esta tupla (p. ej. ('SLA',)).
PANELES_CON_SMA = ('SLA', 'LNC', 'LPC')

ALFA_SIG = 0.05


# =====================================================================
# 4. COLORES Y ESTILO DE LAS RECTAS
# =====================================================================
# Paleta comprobada para daltonismo. (oscuro = 1ª especie, claro = 2ª)
LINE_COLORS = {
    1000: ("#FBD062", "#B29505"),   # azules
    2000: ("#7B9A14BE", "#C2E1C1EE"),   # naranjas
    3000: ('#0B7A5E', '#5FBF8F'),   # verdes
}

GROSOR_RECTA = 1.0
TRAZOS_NS    = (0, (5, 2.5))
HALO         = True
# True = el eje Y se ajusta a los PUNTOS y las rectas que se salgan se recortan.
# False = el eje Y se amplía para que quepan las rectas enteras.
LIMITAR_Y_A_DATOS = True


# =====================================================================
# 5. TRATAMIENTOS Y ELEVACIONES (puntos)
# =====================================================================
# Forma = tratamiento.  >>> EDITAR <<< el Control no tenía forma asignada:
#                       uso un rombo ('D'). Cámbialo si prefieres otra.
treatment_markers = {'C': 'D', 'N': 'o', 'P': 's', 'NP': '^'}
treatment_labels  = {'C': 'Control', 'N': 'N', 'P': 'P', 'NP': 'N + P'}

# Relleno = elevación.  >>> EDITAR <<< '#7FBF7' tenía 5 dígitos (no es válido);
#                       he usado '#7FBF7F'. Corrígelo si era otro.
#elevation_colors = {1000: '#FFE2A8', 2000: '#C7E6A3', 3000: '#7FBF7B'} #colores verdes
elevation_colors = {1000: '#F7F7F7', 2000: '#DADADA', 3000: "#707070"}

COLOR_BORDE  = 'black'
GROSOR_BORDE = 0.5
TAMANO       = 22
ALFA_PUNTOS  = 0.75


# =====================================================================
# 6. TEXTO, TAMAÑO Y POSICIONES
# =====================================================================
ANCHO_MM = 180
ALTO_MM  = 185
FS_EJES  = 9
FS_TICKS = 8
FS_LEY   = 8
FS_LETRA = 11

trait_labels = [r'SLA (cm$^2$ g$^{-1}$)', r'LNC (mg g$^{-1}$)', r'LPC (mg g$^{-1}$)']
Y_LABEL = r'iWUE ($\mu$mol mol$^{-1}$)'

# Posiciones verticales (fracción de la figura, 0 = abajo). Ajusta si cambias ALTO_MM.
BOTTOM_PANELES = 0.565    # borde inferior de los paneles
Y_FILA_LEYENDA = 0.425    # tratamiento | elevación
Y_FILA_SIG     = 0.385    # clave continua / a trazos
TABLA_TOP      = 0.375    # parte de arriba de la tabla de ecuaciones
TABLA_BOTTOM   = 0.005    # parte de abajo


# =====================================================================
# Auxiliares
# =====================================================================
def _italica(nombre):
    """Cursiva (mathtext) salvo 'sp.', 'nov.', 'cf.', 'aff.'."""
    redonda = ('sp.', 'nov.', 'cf.', 'aff.')
    trozos, cursiva = [], []
    for w in nombre.split(' '):
        if w in redonda:
            if cursiva:
                trozos.append(r'$\it{' + r'\,'.join(cursiva) + '}$')
                cursiva = []
            trozos.append(w)
        else:
            cursiva.append(w)
    if cursiva:
        trozos.append(r'$\it{' + r'\,'.join(cursiva) + '}$')
    return ' '.join(trozos)


def _nombre(sp, formato=None):
    """Nombre a mostrar según 'name_1' (género) o 'name_2' (abreviado)."""
    formato = formato or FORMATO_NOMBRE
    if formato not in ('name_1', 'name_2'):
        raise ValueError("formato debe ser 'name_1' o 'name_2'")
    for clave, n1, n2, _ in ESPECIES:
        if clave == sp:
            return n1 if formato == 'name_1' else n2
    return sp


def _color(sp):
    misma = [s for s, _, _, e in ESPECIES if e == ELEV[sp]]
    return LINE_COLORS[ELEV[sp]][min(misma.index(sp), 1)]


def _estilo(p):
    return '-' if p < ALFA_SIG else TRAZOS_NS


def _ecuacion(slope, intercept):
    signo = '−' if slope < 0 else '+'
    # y = a ± b·x  escrito con la pendiente al final
    a = f"{intercept:g}".replace('-', '−')
    return f"y = {a} {signo} {abs(slope):g}x"


def _dibujar_sma(ax, df, col_trait, clave):
    efectos = ([pe.Stroke(linewidth=GROSOR_RECTA + 1.6, foreground='white'), pe.Normal()]
               if HALO else None)
    for sp, (slope, intercept, r2, p, p_txt) in SMA[clave].items():
        x0, x1 = RANGOS[clave][sp]
        datos = df.loc[df['elevation_m'] == ELEV[sp], col_trait].dropna()
        if datos.empty:
            datos = df[col_trait].dropna()
        x0 = datos.min() if x0 is None else x0
        x1 = datos.max() if x1 is None else x1
        x = np.linspace(x0, x1, 100)
        ax.plot(x, intercept + slope * x, color=_color(sp), linestyle=_estilo(p),
                linewidth=GROSOR_RECTA, solid_capstyle='round', dash_capstyle='round',
                path_effects=efectos, zorder=4)


def _tabla_3col(fig, rect, clave, formato=None, L=0.07):
    """
    Leyenda de ecuaciones en 3 columnas (una por elevación) para un solo panel.
    Cada especie ocupa un bloque de 4 líneas:
        ── Nombre
        y = a ± bx
        R² = ..
        p ..
    rect : [x, y, ancho, alto] en fracción de figura
    """
    tab = fig.add_axes(rect)
    tab.set_axis_off()
    tab.set_xlim(0, 1)
    tab.set_ylim(0, 1)

    elevs = sorted({e for *_, e in ESPECIES})
    ancho_col = 1 / len(elevs)
    max_sp = max(sum(1 for *_, e in ESPECIES if e == el) for el in elevs)
    # unidades de altura: 1 cabecera + 4 líneas por especie + 0.6 de hueco
    n_lineas = 1.1 + max_sp * 4 + (max_sp - 1) * 0.6
    h = 1 / (n_lineas + 0.3)

    tab.text(0.5, 1.02, f'iWUE vs. {clave}', fontsize=FS_LEY, fontweight='bold',
             va='bottom', ha='center')

    for j, el in enumerate(elevs):
        x0 = j * ancho_col + 0.01
        y = 1 - h * 0.5
        tab.text(x0, y, f'{el} m', fontsize=FS_LEY, fontweight='bold',
                 va='center', ha='left')
        y -= h * 1.1
        for sp in [s for s, _, _, e in ESPECIES if e == el]:
            if sp not in SMA[clave]:
                continue
            slope, intercept, r2, p, p_txt = SMA[clave][sp]
            tab.plot([x0, x0 + L], [y, y], color=_color(sp), linestyle=_estilo(p),
                     linewidth=GROSOR_RECTA + 0.4, solid_capstyle='butt',
                     dash_capstyle='butt')
            xt = x0 + L + 0.015
            tab.text(xt, y, _italica(_nombre(sp, formato)), fontsize=FS_LEY,
                     va='center', ha='left')
            tab.text(x0, y - h, _ecuacion(slope, intercept), fontsize=FS_LEY,
                     va='center', ha='left')
            tab.text(x0, y - 2 * h, f'R² = {r2:.2f}', fontsize=FS_LEY,
                     va='center', ha='left', color='#333333')
            tab.text(x0, y - 3 * h, f'p {p_txt}', fontsize=FS_LEY,
                     va='center', ha='left', color='#333333')
            y -= h * 4.6
        if j > 0:
            tab.axvline(j * ancho_col - 0.005, ymin=0.02, ymax=0.98,
                        color='#BBBBBB', linewidth=0.5)


def _tabla_ecuaciones(fig, rect, columnas, x_especie=0.005, L=0.05, formato=None):
    """
    Tabla de ecuaciones: una fila por especie.
    rect     : [x, y, ancho, alto] de la tabla, en fracción de figura
    columnas : lista de (x_izquierda_en_fracción_de_figura, clave, cabecera)
    """
    tab = fig.add_axes(rect)
    tab.set_axis_off()
    # coordenadas X en fracción de FIGURA para alinear con los paneles
    tab.set_xlim(rect[0], rect[0] + rect[2])
    tab.set_ylim(0, 1)
    n = len(ESPECIES)
    alto_fila = 1 / (n + 0.9)
    y_cab = 1 - alto_fila * 0.45

    tab.text(x_especie, y_cab, 'Species', fontsize=FS_LEY, fontweight='bold',
             va='center', ha='left')
    for x0, clave, cab in columnas:
        tab.text(x0, y_cab, cab, fontsize=FS_LEY, fontweight='bold', va='center', ha='left')

    for i, (sp, _, _, elev) in enumerate(ESPECIES):
        yc = 1 - alto_fila * (i + 1.45)
        if i > 0 and ESPECIES[i - 1][3] != elev:
            tab.axhline(yc + alto_fila * 0.5, color='#BBBBBB', linewidth=0.5)

        tab.text(x_especie, yc + alto_fila * 0.18, _italica(_nombre(sp, formato)), fontsize=FS_LEY,
                 va='center', ha='left')
        tab.text(x_especie, yc - alto_fila * 0.22, f'{elev} m', fontsize=FS_LEY,
                 va='center', ha='left', color='#444444')

        for x0, clave, _ in columnas:
            if sp not in SMA[clave]:
                continue
            slope, intercept, r2, p, p_txt = SMA[clave][sp]
            tab.plot([x0, x0 + L], [yc, yc], color=_color(sp), linestyle=_estilo(p),
                     linewidth=GROSOR_RECTA, solid_capstyle='butt', dash_capstyle='butt')
            tab.text(x0 + L + 0.01, yc + alto_fila * 0.18, _ecuacion(slope, intercept),
                     fontsize=FS_LEY, va='center', ha='left')
            tab.text(x0 + L + 0.01, yc - alto_fila * 0.22,
                     f'R² = {r2:.2f}, p {p_txt}', fontsize=FS_LEY, va='center', ha='left')


def _preparar(df):
    plt.rcParams.update({'font.family': 'sans-serif',
                         'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
                         'mathtext.default': 'regular',
                         'svg.fonttype': 'none',
                         'pdf.fonttype': 42})
    en_datos = set(df['Sub'].dropna().unique())
    print('Valores en la columna Sub:', sorted(en_datos))
    for clave in treatment_markers:
        if clave not in en_datos:
            print(f'AVISO: "{clave}" no está en la columna Sub; ese tratamiento no se dibujará.')


def _puntos(ax, df, trait, var):
    for treatment in treatment_markers:
        for elevation in elevation_colors:
            sub = df[(df['Sub'] == treatment) & (df['elevation_m'] == elevation)]
            if len(sub) == 0:
                continue
            ax.scatter(sub[trait], sub[var],
                       facecolor=elevation_colors[elevation],
                       edgecolor=COLOR_BORDE, linewidth=GROSOR_BORDE,
                       marker=treatment_markers[treatment], s=TAMANO,
                       alpha=ALFA_PUNTOS, zorder=3 if treatment == 'C' else 2)


def _estetica(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='both', labelsize=FS_TICKS)


def _limitar_y(ax, df, var):
    if LIMITAR_Y_A_DATOS:
        yv = df[var].dropna()
        m = 0.05 * (yv.max() - yv.min())
        ax.set_ylim(yv.min() - m, yv.max() + m)


def _handles():
    trat = [Line2D([0], [0], marker=treatment_markers[k], linestyle='None',
                   markerfacecolor='white', markeredgecolor=COLOR_BORDE,
                   markeredgewidth=GROSOR_BORDE, markersize=6, label=treatment_labels[k])
            for k in treatment_markers]
    # Elevación: rectángulos de color (no una forma, para no confundir con tratamiento)
    elev = [Patch(facecolor=elevation_colors[e], edgecolor=COLOR_BORDE,
                  linewidth=GROSOR_BORDE, label=f'{e} m')
            for e in elevation_colors]
    sig = [Line2D([0], [0], color='black', linestyle='-', linewidth=GROSOR_RECTA,
                  label='SMA slope p < 0.05'),
           Line2D([0], [0], color='black', linestyle=TRAZOS_NS, linewidth=GROSOR_RECTA,
                  label='SMA slope p ≥ 0.05')]
    return trat, elev, sig


LEY_COMUN = dict(loc='lower center', frameon=False, fontsize=FS_LEY,
                 title_fontsize=FS_LEY, columnspacing=0.9)


# =====================================================================
# FUNCIÓN PRINCIPAL
# =====================================================================
def plot_traits_numex(df,
                      var='iWUE_Bernacchi (μmol/mol)',
                      traits=('Specific leaf area (cm²/g)', 'LNC', 'LPC'),
                      nombres=None):
    """
    nombres: 'name_1' (solo género) o 'name_2' (abreviado). None = FORMATO_NOMBRE
    df     : tabla con 'Sub' (tratamiento) y 'elevation_m'
    var    : columna del eje Y
    traits : columnas de SLA, LNC y LPC (en ese orden: paneles A, B, C)
    """
    _preparar(df)

    fig, axes = plt.subplots(1, 3, figsize=(ANCHO_MM / 25.4, ALTO_MM / 25.4), sharey=True)
    plt.subplots_adjust(left=0.20, right=0.99, top=0.98, bottom=BOTTOM_PANELES, wspace=0.10)

    claves = ('SLA', 'LNC', 'LPC')
    for i, (ax, trait, clave) in enumerate(zip(axes, traits, claves)):
        _puntos(ax, df, trait, var)
        if clave in PANELES_CON_SMA:
            _dibujar_sma(ax, df, trait, clave)
        ax.set_xlabel(trait_labels[i], fontsize=FS_EJES)
        if i == 0:
            ax.set_ylabel(Y_LABEL, fontsize=FS_EJES)
        ax.text(0.02, 0.98, chr(65 + i), transform=ax.transAxes,
                fontsize=FS_LETRA, fontweight='bold', va='top')
        _estetica(ax)
    _limitar_y(axes[0], df, var)          # sharey: vale para los tres

    trat, elev, sig = _handles()
    fig.legend(handles=trat, bbox_to_anchor=(0.36, Y_FILA_LEYENDA), ncol=4,
               title='Treatment', handletextpad=0.3, **LEY_COMUN)
    fig.legend(handles=elev, bbox_to_anchor=(0.76, Y_FILA_LEYENDA), ncol=3,
               title='Elevation', handletextpad=0.5, **LEY_COMUN)
    if PANELES_CON_SMA:
        fig.legend(handles=sig, bbox_to_anchor=(0.58, Y_FILA_SIG), ncol=2,
                   handlelength=2.6, **LEY_COMUN)
        columnas = [(ax.get_position().x0, clave, f'{letra}  iWUE vs. {clave}')
                    for ax, clave, letra in zip(axes, claves, 'ABC')
                    if clave in PANELES_CON_SMA]
        _tabla_ecuaciones(fig, [0, TABLA_BOTTOM, 1, TABLA_TOP - TABLA_BOTTOM], columnas,
                          formato=nombres)

    return fig


# =====================================================================
# UN SOLO PANEL (p. ej. solo A)
# =====================================================================
# Tamaño pensado para una columna de revista (~90 mm). Ajusta si quieres.
PANEL_ANCHO_MM = 90
PANEL_ALTO_MM  = 175
# Posiciones (fracción de la figura) para la figura de un panel
P_BOTTOM_PANEL = 0.53     # borde inferior del panel
P_Y_LEYENDAS   = 0.435    # parte de ARRIBA de las tres columnas de leyenda
P_X_LEYENDAS   = (0.03, 0.37, 0.66)   # borde izquierdo: Treatment, Elevation, SMA slope
P_TABLA_TOP    = 0.31


def plot_panel(df, clave='SLA',
               var='iWUE_Bernacchi (μmol/mol)',
               trait=None, letra=None, con_sma=True,
               nombres=None, columnas_tabla=3):
    """
    Dibuja UN panel con sus leyendas y su columna de ecuaciones.

    clave   : 'SLA', 'LNC' o 'LPC'
    trait   : columna del eje X en df (por defecto la que corresponde a `clave`)
    letra   : letra del panel ('A', 'B'...). None = sin letra.
    con_sma : False = solo puntos, sin rectas ni tabla
    nombres : 'name_1' (solo género) o 'name_2' (abreviado). None = FORMATO_NOMBRE
    columnas_tabla : 3 = ecuaciones en 3 columnas (una por elevación)
                     1 = una fila por especie (formato anterior)
    """
    columnas_df = {'SLA': 'Specific leaf area (cm²/g)', 'LNC': 'LNC', 'LPC': 'LPC'}
    idx = ('SLA', 'LNC', 'LPC').index(clave)
    trait = trait or columnas_df[clave]

    _preparar(df)
    fig, ax = plt.subplots(figsize=(PANEL_ANCHO_MM / 25.4, PANEL_ALTO_MM / 25.4))
    plt.subplots_adjust(left=0.17, right=0.97, top=0.98, bottom=P_BOTTOM_PANEL)

    _puntos(ax, df, trait, var)
    if con_sma:
        _dibujar_sma(ax, df, trait, clave)
    ax.set_xlabel(trait_labels[idx], fontsize=FS_EJES)
    ax.set_ylabel(Y_LABEL, fontsize=FS_EJES)
    if letra:
        ax.text(0.02, 0.98, letra, transform=ax.transAxes,
                fontsize=FS_LETRA, fontweight='bold', va='top')
    _estetica(ax)
    _limitar_y(ax, df, var)

    trat, elev, sig = _handles()
    # Tres columnas de leyenda: Treatment | Elevation | SMA slope
    col = dict(loc='upper left', frameon=False, fontsize=FS_LEY, title_fontsize=FS_LEY,
               ncol=1, alignment='left', labelspacing=0.35, borderaxespad=0,
               borderpad=0)
    fig.legend(handles=trat, bbox_to_anchor=(P_X_LEYENDAS[0], P_Y_LEYENDAS),
               title='Treatment', handletextpad=0.4, **col)
    fig.legend(handles=elev, bbox_to_anchor=(P_X_LEYENDAS[1], P_Y_LEYENDAS),
               title='Elevation', handletextpad=0.4, **col)
    if con_sma:
        sig_corta = [Line2D([0], [0], color='black', linestyle='-',
                            linewidth=GROSOR_RECTA, label='p < 0.05'),
                     Line2D([0], [0], color='black', linestyle=TRAZOS_NS,
                            linewidth=GROSOR_RECTA, label='p ≥ 0.05')]
        fig.legend(handles=sig_corta, bbox_to_anchor=(P_X_LEYENDAS[2], P_Y_LEYENDAS),
                   title='SMA slope', handlelength=2.6, handletextpad=0.4, **col)
        if columnas_tabla == 3:
            _tabla_3col(fig, [0.03, 0.01, 0.95, P_TABLA_TOP - 0.04], clave,
                        formato=nombres)
        else:
            _tabla_ecuaciones(fig, [0, 0.005, 1, P_TABLA_TOP - 0.005],
                              [(0.47, clave, f'iWUE vs. {clave}')],
                              x_especie=0.04, L=0.09, formato=nombres)
    return fig


def guardar(fig, nombre, formatos=('pdf', 'svg', 'png'), dpi=600):
    """Guarda la figura en varios formatos: guardar(fig, 'Fig_A')."""
    for f in formatos:
        fig.savefig(f'{nombre}.{f}', dpi=dpi if f == 'png' else None)
    print('Guardado:', ', '.join(f'{nombre}.{f}' for f in formatos))


def texto_alternativo(nombres=None):
    """Borrador de alt text (revísalo antes de enviarlo)."""
    partes = []
    for clave, nombre in (('SLA', 'specific leaf area'), ('LNC', 'leaf nitrogen'),
                          ('LPC', 'leaf phosphorus')):
        if clave not in PANELES_CON_SMA:
            continue
        sig = [_nombre(sp, nombres) for sp, v in SMA[clave].items() if v[3] < ALFA_SIG]
        if sig:
            partes.append(f"For {nombre}, slopes were significant (solid lines) for "
                          f"{', '.join(sig)}; the remaining species are shown as dashed lines.")
        else:
            partes.append(f"For {nombre}, no species showed a significant slope "
                          f"(all lines dashed).")
    return ("Three scatter plots of intrinsic water-use efficiency (iWUE, y-axis) against "
            "specific leaf area (A), leaf nitrogen concentration (B) and leaf phosphorus "
            "concentration (C). Point shape indicates nutrient treatment (control, N, P, N+P) "
            "and point colour indicates elevation (1000, 2000, 3000 m). Each panel shows a "
            "standardized major axis regression line per species, coloured by elevation. "
            + ' '.join(partes))


# =====================================================================
# USO
# =====================================================================
if __name__ == '__main__':
    RUTA = 'Summary.xlsx'          # >>> EDITAR <<< ruta a tus datos

    if os.path.exists(RUTA):
        df = pd.read_excel(RUTA)
    else:
        print(f'No encuentro {RUTA}: uso datos simulados de prueba.')
        rng = np.random.default_rng(1)
        filas = []
        for sp, _, _, elev in ESPECIES:
            for _ in range(16):
                filas.append({'Sub': rng.choice(['C', 'N', 'P', 'NP']),
                              'elevation_m': elev,
                              'Specific leaf area (cm²/g)': rng.uniform(40, 110),
                              'LNC': rng.uniform(10, 22),
                              'LPC': rng.uniform(0.5, 1.5),
                              'iWUE_Bernacchi (μmol/mol)': rng.uniform(20, 110)})
        df = pd.DataFrame(filas)

    # Figura completa (A, B, C)
    #   nombres='name_1' -> solo género ; nombres='name_2' -> abreviado
    fig = plot_traits_numex(df, nombres='name_2')
    guardar(fig, 'Fig_iWUE_traits_SMA')

    # Solo el panel A (SLA), ecuaciones en 3 columnas
    fig_a = plot_panel(df, clave='SLA', nombres='name_1', columnas_tabla=3)
    guardar(fig_a, 'Fig_iWUE_SLA_SMA')
    print('\nAlt text (borrador):\n' + texto_alternativo())
