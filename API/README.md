# Digitale Meter Web API

Een Web API voor het ontsluiten van gegevens uit een Data Warehouse over energieverbruik, zonuren en Belpex-prijzen. Gebouwd met Flask, volgt REST-principes, en retourneert JSON.

## Installatie

1. Zorg dat Python 3.x is geïnstalleerd.
2. Installeer de benodigde packages:

   ```bash
   pip install flask flask-sqlalchemy pyodbc python-dotenv flask-swagger-ui
   ```

3. Configureer de databaseverbinding in een `.env`-bestand:

   ```env
   SERVER=<jouw-server, bijv. 127.0.0.1,1500>
   DATABASE=DEPProject
   USERNAME=<jouw-gebruikersnaam>
   PASSWORD=<jouw-wachtwoord>
   API_PORT=5000
   ```

4. Start de API:

   ```bash
   python app.py
   ```

## Endpoints

De API draait op `http://localhost:5000` (of de ingestelde poort).

## Documentatie staat op /docs

### 1. Totale verbruik en injectie per maand

- **URL**: `/verbruik-injectie/<eanid>/<yyyymm>`
- **Methode**: GET
- **Parameters**:
  - `eanid`: Gebruikers-EANID (string)
  - `yyyymm`: Maand (YYYYMM, bijv. 202205)
- **Voorbeeld**:
  
   ```bash
   curl http://localhost:5000/verbruik-injectie/123456789/202205
   ```

- **Response**:
  
   ```json
   {
     "verbruik_kWh": 500,
     "injectie_kWh": 200
   }
   ```

### 2. Gemiddelde zonuren (afgelopen 31 dagen)

- **URL**: `/zonuren/<station_id>`
- **Methode**: GET
- **Parameters**:
  - `station_id`: Meetstation-ID (integer)
- **Voorbeeld**:
  
   ```bash
   curl http://localhost:5000/zonuren/2
   ```

- **Response**:

   ```json
   {
     "gemiddeld_zonuren_per_dag": 5.5
   }
   ```

### 3. Voeg/update een Belpex-waarde

- **URL**: `/belpex`
- **Methode**: PUT
- **Body** (JSON):
  - `timestamp`: YYYY-MM-DDTHH:MM:SS (bijv. 2025-05-07T14:30:00)
  - Alternatief: `date` (YYYY-MM-DD) en `time` (HH:MM:SS)
  - `price`: Prijs (number)
  - `price_type`: `"BelpexPrice"` of `"Belpex_RLP_MPrice"`
- **Voorbeeld**:

   ```bash
   curl -X PUT http://localhost:5000/belpex \
   -H "Content-Type: application/json" \
   -d '{"timestamp": "2025-05-07T14:30:00", "price": 175.50, "price_type": "BelpexPrice"}'
   ```

- **Response**:

   ```json
   {
     "message": "Belpex-waarde succesvol ingevoegd of geüpdatet"
   }
   ```

## Documentatie

Zie `openapi.yaml` in deze folder voor een gedetailleerde OpenAPI-specificatie. Je kunt deze bekijken met tools zoals Swagger UI.

## Opmerkingen

- Vereist een draaiende SQL Server-database met de juiste stored procedures.
- Test met Postman of `curl`.
