import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt

data_path = "./../data/cleaned_dataset.csv"
model_path = "./../models/model.pkl"

@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

@st.cache_resource
def load_model(path: str):
    return joblib.load(path)

df = load_data(data_path)
model = load_model(model_path)




st.title("Delays Predictions")
st.write("your delays predictions and analysis app")

# Summary statistics
st.subheader("Summary statistics")

# We define a function for build key metrics : average delays, total trips, punctuality rate 

def build_metrics(df)-> dict:
    
    trips_planned = df["Nombre de circulations prévues"]
    trains_delayed = df["Nombre de trains en retard à l'arrivée"]
    
    # Total of all planned trips
    total_trips = int(trips_planned.sum()) 
    
    
    # Average delays
    delays = df["Retard moyen des trains en retard à l'arrivée"]
    average_delay = (delays * trips_planned).sum()/ trips_planned.sum()



    # Punctuality rate 
    punctuality = (1 - (trains_delayed.sum()/ trips_planned.sum()))* 100

    return{
        "average delays": average_delay,
        "total trips": total_trips,
        "punctuality rate": punctuality,
    }

# We define a fonction to display metrics about all train stations or for just one station.

def display_metrics(df):
    metrics = build_metrics(df)


    col1, col2, col3 = st.columns(3)

    col1.metric("Average dalays", f"{metrics["average delays"]:} min")
    col2.metric("Total trips", f"{metrics["total trips"]:}")
    col3.metric("Punctuality rate", f"{metrics["punctuality rate"]:}%")

# we define a function to filter a station if which want metrics about juste one station 
def filter_station_metrics(df) -> pd.DataFrame:
    stations = sorted(df["Gare de départ"].unique())
    stations  = ["all"] + stations
    
    station_select = st.selectbox("Filter by train station", stations)
    
    if station_select == "all":
        return df
    return df[df["Gare de départ"] == station_select]

df_filtered = filter_station_metrics(df)

display_metrics(df_filtered)

# Plot about the average dalay per month
st.subheader("Delay distribution visualization")

delay_by_month = df_filtered.groupby("month")["Retard moyen des trains en retard à l'arrivée"].mean()
plt.figure() 
plt.plot(delay_by_month.index, delay_by_month.values)
plt.xlabel("Month")
plt.ylabel("Average dealay (min)")
st.pyplot(plt) 





# Users inputs 
st.subheader("Delay Predictions")


service = st.selectbox(
    "Service",
    ["National", "International"]
)
gare_depart = st.selectbox(
    "Gare de depart",
    ['PARIS MONTPARNASSE', 'LA ROCHELLE VILLE', 'NANTES', 'PARIS NORD',
 'MARSEILLE ST CHARLES', 'DUNKERQUE', 'PARIS LYON', 'MARNE LA VALLEE',
 'LYON PART DIEU', 'PARIS EST', 'ITALIE', 'LAUSANNE','LAVAL', 'VANNES', 'METZ',
 'LILLE', 'DOUAI', 'BORDEAUX ST JEAN', 'PARIS VAUGIRARD', 'AVIGNON TGV',
 'BESANCON FRANCHE COMTE TGV', 'CHAMBERY CHALLES LES EAUX', 'PERPIGNAN',
 'RENNES', 'ANGERS SAINT LAUD', 'ANGOULEME', 'BREST', 'QUIMPER', 'STRASBOURG',
 'TOURCOING', 'BELLEGARDE (AIN)', 'GRENOBLE', 'MONTPELLIER', 'NICE VILLE',
 'ZURICH', 'BARCELONA', 'ST MALO', 'TOULOUSE MATABIAU', 'DIJON VILLE', 'NIMES',
 'VALENCE ALIXAN TGV', 'LE MANS', 'POITIERS', 'NANCY', 'ARRAS',
 'AIX EN PROVENCE TGV', 'ANNECY', 'LE CREUSOT MONTCEAU MONTCHANIN',
 'MACON LOCHE', 'SAINT ETIENNE CHATEAUCREUX', 'TOULON', 'MADRID', 'FRANCFORT',
 'GENEVE', 'MULHOUSE VILLE', 'STUTTGART', 'TOURS', 'REIMS',
 'ST PIERRE DES CORPS', 'SAINT MALO'])
gare_arrivee = st.selectbox(
    "Gare d'arrivée",
    ['PARIS MONTPARNASSE', 'LA ROCHELLE VILLE', 'NANTES', 'PARIS NORD',
 'MARSEILLE ST CHARLES', 'DUNKERQUE', 'PARIS LYON', 'MARNE LA VALLEE',
 'LYON PART DIEU', 'PARIS EST', 'ITALIE', 'LAUSANNE','LAVAL', 'VANNES', 'METZ',
 'LILLE', 'DOUAI', 'BORDEAUX ST JEAN', 'PARIS VAUGIRARD', 'AVIGNON TGV',
 'BESANCON FRANCHE COMTE TGV', 'CHAMBERY CHALLES LES EAUX', 'PERPIGNAN',
 'RENNES', 'ANGERS SAINT LAUD', 'ANGOULEME', 'BREST', 'QUIMPER', 'STRASBOURG',
 'TOURCOING', 'BELLEGARDE (AIN)', 'GRENOBLE', 'MONTPELLIER', 'NICE VILLE',
 'ZURICH', 'BARCELONA', 'ST MALO', 'TOULOUSE MATABIAU', 'DIJON VILLE', 'NIMES',
 'VALENCE ALIXAN TGV', 'LE MANS', 'POITIERS', 'NANCY', 'ARRAS',
 'AIX EN PROVENCE TGV', 'ANNECY', 'LE CREUSOT MONTCEAU MONTCHANIN',
 'MACON LOCHE', 'SAINT ETIENNE CHATEAUCREUX', 'TOULON', 'MADRID', 'FRANCFORT',
 'GENEVE', 'MULHOUSE VILLE', 'STUTTGART', 'TOURS', 'REIMS',
 'ST PIERRE DES CORPS', 'SAINT MALO'])
duree = st.number_input("Durée moyenne du trajet(minutes)")
circulations = st.number_input("Nombre de circulations prévues")
date_input = st.date_input("Date") 

date = pd.to_datetime(date_input)

month = int(date.month)

day = int(date.dayofweek)

# prediction

if st.button("predict"):
    data_input = pd.DataFrame([{
    "Service":service,
    "Gare de départ": gare_depart,
    "Gare d'arrivée":gare_arrivee,
    "Durée moyenne du trajet": float(duree),
    "Nombre de circulations prévues":int(circulations),
    "month":month,
    "day":day,

    }])
    predic = model.predict(data_input)
    st.subheader("Results")
    st.write(f"Overall dalay predicted: {predic[0]} min")
