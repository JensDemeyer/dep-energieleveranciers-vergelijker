import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_swagger_ui import get_swaggerui_blueprint
from sqlalchemy import text
from datetime import datetime
load_dotenv()

# Configuraties uit .env
SERVER = os.getenv('SERVER', '127.0.0.1,1500')
DATABASE = os.getenv('DATABASENAAM', 'DEPProject')
USERNAME = os.getenv('DBUSER', 'SA')
PASSWORD = os.getenv('DB_PASSWORD')
API_PORT = os.getenv('API_PORT', '5000')

# Flask app initialiseren
app = Flask(__name__, static_url_path='', static_folder='.')

SWAGGER_URL = '/docs'
API_URL = '/OpenAPI.yaml'
# SQLAlchemy configuratie voor SQL Server
db_uri = (
    f"mssql+pyodbc://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}"
    "?driver=ODBC+Driver+17+for+SQL+Server"
)
app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# docs
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "My API Docs"}
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

# @app.route('/openapi.yaml')
# def send_yaml():
#     return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'openapi.yaml')

@app.route('/')
def index():
    return 'API is running'

# Helper: timestamp naar date_key en time_key omzetten
def convert_timestamp_to_keys(timestamp_str):
    try:
        dt = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%S")
        date_key = int(dt.strftime("%Y%m%d"))
        time_key = int(f"{dt.hour}{dt.minute:02d}")
        return date_key, time_key
    except ValueError as e:
        raise ValueError(
            f"Ongeldig timestampformaat, verwacht YYYY-MM-DDTHH:MM:SS. Fout: {e}"
        )

# 1. Verbruik en injectie ophalen
@app.route('/verbruik-injectie/<eanid>/<yyyymm>', methods=['GET'])
def get_verbruik_injectie(eanid, yyyymm):
    # Parse jaar en maand
    try:
        year = int(yyyymm[:4])
        month = int(yyyymm[4:])
    except ValueError:
        return jsonify({'error': 'yyyymm moet in formaat JJJJMM zijn'}), 400

    try:
        sql = text("EXEC GetVerbruikInjectie :eanid, :year, :month")
        row = db.session.execute(
            sql, {'eanid': eanid, 'year': year, 'month': month}
        ).fetchone()
        if not row:
            return jsonify({'message': 'Geen data gevonden'}), 404

        result = {
            'verbruik_kWh': row.TotalConsumption if row.TotalConsumption is not None else 0,
            'injectie_kWh': row.TotalInjection if row.TotalInjection is not None else 0
        }

        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 2. Zonuren laatste 31 dagen
@app.route('/zonuren/<station_id>', methods=['GET'])
def get_zonuren(station_id):
    try:
        sql = text("EXEC GetGemiddeldeZonuren :station_id")
        row = db.session.execute(sql, {'station_id': station_id}).fetchone()
        if not row:
            return jsonify({'message': 'Geen data gevonden'}), 404

        avg_sun = round(row.AvgSunDuration or 0, 2) if row.AvgSunDuration is not None else 0
        return jsonify({'gemiddeld_zonuren_per_dag': avg_sun}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Helper: timestamp naar date en time strings
def parse_iso_timestamp(ts: str):
    try:
        dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S")
        return dt.date().isoformat(), dt.time().isoformat(timespec='seconds')
    except ValueError as e:
        raise ValueError(
            f"Ongeldig timestampformaat, verwacht YYYY-MM-DDTHH:MM:SS. Fout: {e}"
        )

# BELPEX UpdateInsert endpoint
@app.route('/belpex', methods=['PUT'])
def upsert_belpex():
    data = request.get_json() or {}
    # client kan óf aparte date & time sturen, óf één ISO-timestamp
    date = data.get('date')
    time = data.get('time')
    iso_ts = data.get('timestamp')

    # support voor "timestamp": parse naar date+time
    if iso_ts and (not date or not time):
        try:
            date, time = parse_iso_timestamp(iso_ts)
        except ValueError as ve:
            return jsonify({'error': str(ve)}), 400

    price     = data.get('price')
    price_type= data.get('price_type')  # 'BelpexPrice' of 'Belpex_RLP_MPrice'

    # Validatie inputs
    if not all([date, time, price, price_type]):
        return jsonify({
            'error': 'Vereist: date, time (of timestamp), price en price_type'
        }), 400

    if price_type not in ['BelpexPrice', 'Belpex_RLP_MPrice']:
        return jsonify({'error': 'Ongeldig price_type'}), 400

    # bepaal welke SP-parameter we vullen
    belpex_price = price if price_type == 'BelpexPrice'       else None
    rlp_price    = price if price_type == 'Belpex_RLP_MPrice' else None

    try:
        sql = text(
            "EXEC UpdateInsertBelpexValue "
            ":date, :time, :BelpexPrice, :BelpexRLP"
        )
        db.session.execute(
            sql,
            {
                'date': date,
                'time': time,
                'BelpexPrice': belpex_price,
                'BelpexRLP': rlp_price
            }
        )
        db.session.commit()
        return jsonify({
            'message': 'Belpex-waarde succesvol ingevoegd of geüpdatet'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(API_PORT))

