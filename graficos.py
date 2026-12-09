import streamlit as st
import pandas as pd
import plotly.express as px






st.set_page_config(page_title="Dashboard Cultivos", layout= "wide")
st.title("Dashboard de Cultivos")

df_agricola= pd.read_csv('dataset_agricola_limpio.csv')



# 1. Convertir la columna a fecha de verdad
df_agricola['fecha_cosecha'] = pd.to_datetime(df_agricola['fecha_cosecha'], dayfirst=True, errors='coerce')

# 2. Sacar los vacíos
df = df_agricola.dropna(subset=['fecha_cosecha'])









st.sidebar.header("Filtros")
cultuvos=['Todos'] + sorted(df_agricola['cultivo'].dropna().unique().tolist())
cultivo_seleccionado= st.sidebar.selectbox('Cultivo',cultuvos)

fincas=['Todos'] + sorted(df_agricola['finca'].dropna().unique().tolist())
fincas_seleccionadas= st.sidebar.selectbox('Finca',fincas)

min_fecha=df_agricola['fecha_cosecha'].min().date()
max_fecha= df_agricola['fecha_cosecha'].max().date()
fecha_inicio,fecha_fin= st.sidebar.date_input('Rango de fechas', value=(min_fecha,max_fecha))

clasificacion_superficie= sorted(df_agricola['clasificacion_sup'].dropna().unique().tolist())
clasificaciones_seleccionadas= st.sidebar.multiselect('clasificaciones',clasificacion_superficie,default=clasificacion_superficie)

df_filtrado = df_agricola.copy()

if cultivo_seleccionado != "Todos":
    df_filtrado=df_filtrado[df_filtrado['cultivo']==cultivo_seleccionado]

if fincas_seleccionadas != "Todos":
    df_filtrado=df_filtrado[df_filtrado['finca']==fincas_seleccionadas]


df_filtrado=df_filtrado[(df_filtrado['fecha_cosecha']>=pd.to_datetime(fecha_inicio))& (df_filtrado['fecha_cosecha']<=pd.to_datetime(fecha_fin))&(
    df_filtrado['clasificacion_sup'].isin(clasificaciones_seleccionadas)
)]
#kpis en colomnas
col1,col2,col3=st.columns(3)

total_superficie=df_filtrado['superficie_ha'].sum().round()
rendimiento_promedio= df_filtrado['rendimiento_kg_ha'].mean()
conteo_cultivo=df_filtrado['cultivo'].count()

col1.metric('Total superficie (ha)',f"{total_superficie:,.0f}")
col2.metric('Rendimiento promedio (kg/ha)',f"{rendimiento_promedio:,.0f}")
col3.metric('Conteo de cultivos',f"{conteo_cultivo:,.0f}")


mascara = df_filtrado['tipo_riego']!='sin asignar'

df_filtrado=df_filtrado[mascara]

##graficos

produccion_finca_cultivo= (df_filtrado.groupby(['finca','cultivo'],as_index=False)['produccion_kg'].sum().sort_values('produccion_kg', ascending=False)
)
fig = px.bar(
    produccion_finca_cultivo,
    x='finca',
    y='produccion_kg',
    color='cultivo',
    text_auto=".2s",
    color_discrete_map={
        'vid': '#6A1B9A',      # morado para vid
        'papa': '#FFC107',     # amarillo para papa
        'durazno': '#FF7043',  # naranja para durazno
        'tomate': '#D32F2F'    # rojo para tomate
    }
)

# ACÁ CAMBIÁS EL FONDO
fig.update_layout(
    plot_bgcolor='white',   # fondo de adentro del gráfico
    paper_bgcolor='white',  # fondo de afuera
    font=dict(
        family="Arial",
        size=16,
        color="black"
    ),
    legend=dict(
        title="Cultivo"
    ),
    xaxis=dict(
        title="Finca"
    ),
    yaxis=dict(
        title="Producción (kg)"
    ),


    title='Producción por Finca y Cultivo',
    
    

)
fig.update_traces(
    textfont=dict(size=14, color="black"),
    textposition="outside"
)





st.plotly_chart(fig, use_container_width=True, theme=None)
st.dataframe(df_filtrado)

df_filtrado["lluvia_mm"] = df_filtrado["lluvia_mm"].astype(str) + " mm"

df_filtrado["lluvia_mm"] = df_filtrado["lluvia_mm"].astype(str).str.replace(" mm", "", regex=False)
df_filtrado["lluvia_mm"] = pd.to_numeric(df_filtrado["lluvia_mm"], errors='coerce')



df_filtrado['categoria_lluvia'] = pd.cut(
    df_filtrado['lluvia_mm'],
    bins=[0, 50, 150, 1000],
    labels=['Lluvia baja', 'Lluvia media', 'Lluvia alta']
)


rendimiento_riego=(df_filtrado.groupby(['tipo_riego','categoria_lluvia'],as_index=False)['rendimiento_kg_ha'].mean())

fig= px.bar(
    rendimiento_riego,
    x='tipo_riego',
   
    y='rendimiento_kg_ha',
    color = 'categoria_lluvia',
    barmode='group',
    text_auto=".2s"

)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(df_filtrado)


