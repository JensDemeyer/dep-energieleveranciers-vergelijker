# Data Engineering Project: Energieleveranciers Vergelijken

Welkom bij de repository van mijn Data Engineering Project (uitgevoerd voor de Hogeschool Gent). Het doel van dit project is het ophalen, verwerken en analyseren van energietarieven van verschillende leveranciers, om zo te bepalen welke leverancier of welk tariefplan het meest voordelig is voor een specifiek gebruikersprofiel.

## 🚀 Project Architectuur & Workflow

Dit project omvat een volledige data-pijplijn:
1. **Data Extractie**: Geautomatiseerd downloaden en parsen van PDF-tariefkaarten (met `pdfplumber` en `PyMuPDF`).
2. **Data Warehouse (DWH)**: Opslag van de geparste data in een relationele database via SQL-scripts en stored procedures.
3. **Data Analyse & Machine Learning**: Jupyter Notebooks voor het analyseren van de data (`pandas`, `scikit-learn`) om patronen en voordeligste tarieven te voorspellen.
4. **REST API**: Een Flask back-end die de verwerkte data ontsluit, gedocumenteerd via Swagger UI.
5. **Visualisatie**: Dashboards gebouwd in Power BI (scripts en bronbestanden te vinden in de repo).

## 🛠️ Tech Stack

- **Programmeertalen**: Python, SQL
- **Libraries**: `pandas`, `flask`, `sqlalchemy`, `scikit-learn`, `beautifulsoup4`, `pdfplumber`
- **Database**: SQL Server / ODBC
- **Dashboarding**: Power BI

## 📁 Repository Structuur

- `/API`: De Flask REST API code.
- `/DWH`: Scripts voor het Data Warehouse (tabel creatie, stored procedures en Python connectiescripts).
- `/automatisatie`: Scripts voor het geautomatiseerd ophalen en inladen van gegevens.
- `/data`: Input data (bronbestanden zijn genegeerd via `.gitignore` indien te groot).
- `/machine-learning` & `/pandas`: Jupyter notebooks met analyses en ML modellen.

## ⚙️ Lokaal Opzetten

Deze repository is primair bedoeld als **portfolio showcase**. Mocht je delen lokaal willen draaien (zoals de Flask API of analysescripts), dan heb je Python 3.8+ nodig.

1. **Clone de repository**
   ```bash
   git clone <jouw-github-repo-url>
   cd dep1-24-25-g07_dep
   ```

2. **Installeer de afhankelijkheden**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configuratie**
   Kopieer een eventuele `.env.example` of maak lokaal een `.env` bestand aan met de database credentials (deze zitten bewust niet in de repository wegens veiligheid).
