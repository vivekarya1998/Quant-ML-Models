from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# Define color scheme for categories
COLOR_SCHEMES = {
    'header': {
        'bg': colors.HexColor('#1a237e'),
        'text': colors.white,
        'border': colors.HexColor('#0d47a1')
    },
    'indian_exchanges': {
        'bg': colors.HexColor('#e8f5e9'),
        'header_bg': colors.HexColor('#2e7d32'),
        'border': colors.HexColor('#1b5e20')
    },
    'us_exchanges': {
        'bg': colors.HexColor('#e3f2fd'),
        'header_bg': colors.HexColor('#1565c0'),
        'border': colors.HexColor('#0d47a1')
    },
    'european_exchanges': {
        'bg': colors.HexColor('#fce4ec'),
        'header_bg': colors.HexColor('#c62828'),
        'border': colors.HexColor('#b71c1c')
    },
    'asian_exchanges': {
        'bg': colors.HexColor('#fff3e0'),
        'header_bg': colors.HexColor('#e65100'),
        'border': colors.HexColor('#bf360c')
    },
    'crypto': {
        'bg': colors.HexColor('#f3e5f5'),
        'header_bg': colors.HexColor('#6a1b9a'),
        'border': colors.HexColor('#4a148c')
    },
    'indian_sectors': {
        'bg': colors.HexColor('#e0f7fa'),
        'header_bg': colors.HexColor('#00838f'),
        'border': colors.HexColor('#006064')
    },
    'global_sectors': {
        'bg': colors.HexColor('#f1f8e9'),
        'header_bg': colors.HexColor('#33691e'),
        'border': colors.HexColor('#1b5e20')
    },
    'energy_commodities': {
        'bg': colors.HexColor('#fff8e1'),
        'header_bg': colors.HexColor('#f57f17'),
        'border': colors.HexColor('#e65100')
    },
    'precious_metals': {
        'bg': colors.HexColor('#fbe9e7'),
        'header_bg': colors.HexColor('#bf360c'),
        'border': colors.HexColor('#871c04')
    },
    'global_agriculture': {
        'bg': colors.HexColor('#e8f5e9'),
        'header_bg': colors.HexColor('#1b5e20'),
        'border': colors.HexColor('#0a3d0a')
    },
    'india_agriculture': {
        'bg': colors.HexColor('#f1f8e9'),
        'header_bg': colors.HexColor('#33691e'),
        'border': colors.HexColor('#1b5e20')
    },
    'forex': {
        'bg': colors.HexColor('#e8eaf6'),
        'header_bg': colors.HexColor('#283593'),
        'border': colors.HexColor('#1a237e')
    },
    'bonds_reits': {
        'bg': colors.HexColor('#e0f2f1'),
        'header_bg': colors.HexColor('#00695c'),
        'border': colors.HexColor('#004d40')
    },
    'conclusion': {
        'bg': colors.HexColor('#fff3e0'),
        'header_bg': colors.HexColor('#e65100'),
        'border': colors.HexColor('#bf360c')
    }
}

# ---- MARKET TIMINGS (IST) for each exchange category ----
EXCHANGE_TIMINGS = {
    'INDIAN EXCHANGES': (
        'NSE/BSE: 9:15 AM – 3:30 PM IST | MCX: 10:00 AM – 11:30 PM IST | NCDEX: 10:00 AM – 5:00 PM IST'
    ),
    'US EXCHANGES': (
        'NYSE/NASDAQ: 8:00 PM – 2:30 AM IST (next day) | CME/NYMEX: Nearly 24‑hour (with breaks)'
    ),
    'EUROPEAN EXCHANGES': (
        'LSE/Deutsche Börse/Euronext/Borsa Italiana: 1:30 PM – 10:00 PM IST | TSX: 8:00 PM – 2:30 AM IST (next day)'
    ),
    'ASIAN EXCHANGES': (
        'Tokyo/Korea: 5:30 AM – 11:30 AM IST | Shanghai/HK/Singapore: 7:00 AM – 12:30 PM IST | Australia: ~5:30 AM – 12:00 PM IST (varies with DST)'
    ),
    'CRYPTO': '24/7 trading, no fixed hours',
    'INDIAN SECTORS (NSE)': 'Follow NSE timing: 9:15 AM – 3:30 PM IST',
    'GLOBAL SECTORS (S&P 500 / GICS)': 'Follow NYSE/NASDAQ timing: 8:00 PM – 2:30 AM IST (next day)',
    'ENERGY COMMODITIES': 'CME/NYMEX: Nearly 24‑hour | ICE: similar',
    'PRECIOUS & BASE METALS': 'COMEX/LME: varied; major sessions align with US/UK hours',
    'GLOBAL AGRICULTURAL COMMODITIES': 'CME: nearly 24‑hour | ICE: similar',
    'INDIA AGRICULTURAL COMMODITIES': 'NCDEX: 10:00 AM – 5:00 PM IST | MCX agri: similar',
    'FOREX PAIRS': '24‑hour trading (Monday‑Friday)',
    'BONDS · REITs · FIXED INCOME': 'US bond market: 8:00 PM – 2:30 AM IST | India G‑Secs: 9:00 AM – 5:00 PM IST'
}

# All asset data organized by category
ASSET_DATA = {
    'INDIAN EXCHANGES': [
        ['NSE — Nifty 50', 'TFT + XGBoost', 'India VIX, FII Flows', '60–65%', 'ARIMA'],
        ['NSE — Nifty Midcap/Smallcap', 'Stacking Ensemble', 'Retail Sentiment, Volume Surge', '52–57%', 'ARIMA / Linear'],
        ['BSE — Sensex', 'Stacking Ensemble (Blend)', 'Global Risk, Bond Spread', '58–63%', 'Linear Regression'],
        ['MCX — Multi Commodity Exchange', 'TCN-BiLSTM / TCN-BiGRU', 'USD/INR, COMEX Prices', '56–64%', 'ARIMA / VAR'],
        ['NCDEX — Agri Derivatives', 'Prophet + Policy Flags', 'Mandi Arrivals, MSP', '56–63%', 'Global commodity models']
    ],
    'US EXCHANGES': [
        ['NYSE — S&P 500', 'Transformer (Decoder-Only)', 'Fed Rate, CPI, VIX', '61–67%', 'VAR / ARIMA'],
        ['NASDAQ — Nasdaq 100', 'XGBoost (short) / TFT (long)', 'Sentiment NLP, Earnings Surprise', '63–71%', 'ARIMA'],
        ['CME/NYMEX — Crude Futures', 'FTDNN', 'EIA Inventory, OPEC+ Quota', '53–59%', 'VAR / ARDL'],
        ['CBOE — Volatility Surface', 'Transformer + GARCH-X', 'VIX Term Structure, Skew', 'MSE 0.8624', 'LSTM alone']
    ],
    'EUROPEAN EXCHANGES': [
        ['LSE — FTSE 100', 'ANN (93.48% accuracy)', 'BoE Rate, GBP/USD, Oil Price', '93.48%', 'Complex DL models'],
        ['Deutsche Börse — DAX 40', 'ANN / IGA-SVR', 'EUR/USD, China PMI, IFO', '75–82%', 'ARIMA'],
        ['Euronext — CAC 40', 'Logistic Regression / ANN', 'ECB Rate, EUR/USD', '70–78%', 'Complex DL models'],
        ['Borsa Italiana — FTSE MIB', 'ANN', 'ECB Rate, Italian Spreads', '72–80%', 'ARIMA'],
        ['TSX — Toronto Stock Exchange', 'Logistic Regression / RF', 'WTI Crude, Gold Price', '68–75%', 'Complex DL models']
    ],
    'ASIAN EXCHANGES': [
        ['TSE — Nikkei 225', 'BiLSTM / IGA-SVR', 'USD/JPY, BoJ YCC Policy', '62–68%', 'ARIMA'],
        ['SSE — Shanghai Composite', 'ARIMA-GRU Hybrid', 'PBOC Rate, China PMI', '60–65%', 'Pure LSTM'],
        ['HKEX — Hang Seng', 'AGA-LSTM', 'China Policy Risk, DXY', '59–64%', 'ARIMA'],
        ['KRX — KOSPI', 'MEME-AO-LSTM', 'Chip Cycle, USD/KRW', '60–66%', 'Non-global models'],
        ['SGX / ASX — Singapore & Australia', 'XGBoost + Commodity Lag', 'Iron Ore (ASX), Nifty Lag (SGX)', '58–64%', 'ARIMA']
    ],
    'CRYPTO': [
        ['Bitcoin (BTC)', 'Transformer + GRU Hybrid', 'Fear & Greed Index, VIX', 'MAPE 0.035% (GRU)', 'ARIMA / Linear'],
        ['Ethereum (ETH)', 'GRU / Transformer+GRU', 'BTC Lag, DeFi TVL, Gas Fees', 'MAPE 0.044% (GRU)', 'BiLSTM alone'],
        ['Litecoin / XRP / Altcoins', 'LSTM-GRU Hybrid', 'BTC Correlation, Volume', 'MAPE 0.087% (LTC)', 'ARIMA']
    ],
    'INDIAN SECTORS (NSE)': [
        ['Banking (Bank Nifty)', 'XGBoost + Macro', 'RBI Repo Rate, FII Flows', '58–63%', 'ARIMA'],
        ['NBFCs / Financial Services', 'XGBoost + Credit Indicators', 'RBI Rate, AUM Growth', '57–62%', 'ARIMA'],
        ['IT / Technology', 'Transformer + NLP Sentiment', 'USD/INR, US IT PMI', '60–66%', 'Prophet'],
        ['Pharma / Healthcare', 'LSTM + Event Flags', 'USFDA Calendar Events', '56–62%', 'SARIMA'],
        ['FMCG (Most Predictable)', 'ANN / Neural Network', 'Rural CPI, Input Cost', '62–68%', 'ARIMA'],
        ['Auto / EV', 'LSTM (M&M 1531x ratio)', 'Monthly Auto Sales, Fuel Price', '57–63%', 'Linear Models'],
        ['Consumer Durables', 'LSTM (Titan 1997x ratio)', 'Urban CPI, Gold Price', '59–65%', 'Short-lookback'],
        ['Capital Goods / Infrastructure', 'TFT (multi-horizon)', 'Budget Capex, IIP Index', '58–64%', 'HF models'],
        ['Energy / Power / Oil & Gas', 'XGBoost + Policy Features', 'Crude Price, Tariff Binary', '56–61%', 'ARIMA'],
        ['Metals / Steel (Nifty Metal)', 'TCN-BiLSTM', 'China PMI, LME Prices', '56–62%', 'SARIMA'],
        ['Real Estate / REITs', 'HMM + XGBoost', 'Home Loan Rates, Inventory', '54–59%', 'ARIMA / Prophet'],
        ['Telecom', 'XGBoost + Event Flags', 'ARPU, Tariff Hike Binary', '54–60%', 'Pure price models'],
        ['Agri-Business / Crop Protection', 'Prophet + SARIMAX', 'Monsoon, Kharif Acreage', '55–61%', 'Non-seasonal'],
        ['Healthcare / Diagnostics', 'LSTM + Volume Data', 'Patient Volume, Flu Season', '56–61%', 'ARIMA'],
        ['Aviation / Hospitality', 'XGBoost + Crude Lag', 'ATF Price, Load Factor', '53–58%', 'LSTM (regime breaks)'],
        ['Insurance', 'Random Forest', 'Nifty Returns, Bond Yield', '56–61%', 'HF models'],
        ['Utilities / Power Generation', 'Prophet (tariff cycle)', 'Tariff Binary, Coal Cost', '55–60%', 'Momentum models'],
        ['Cement', 'XGBoost + Construction Data', 'Housing Starts, Pet Coke', '56–61%', 'ARIMA']
    ],
    'GLOBAL SECTORS (S&P 500 / GICS)': [
        ['Technology (XLK)', 'Transformer + NLP', 'Fed Rate, Earnings Surprise', '63–71%', 'ARIMA'],
        ['Financials (XLF)', 'RF-LSTM Hybrid', 'Yield Curve (2s10), VIX', '60–66%', 'Simple ARIMA'],
        ['Healthcare (XLV)', 'XGBoost + FDA Events', 'FDA Calendar Binary', '58–64%', 'Non-event models'],
        ['Energy (XLE)', 'GARCH + FTDNN', 'WTI Crude, OPEC+ News', '55–62%', 'VAR'],
        ['Consumer Staples (XLP)', 'ANN / Shallow NN', 'CPI, Input Costs', '63–69%', 'Deep NNs'],
        ['Industrials (XLI)', 'TFT (multi-horizon)', 'ISM PMI, Capex Data', '59–65%', 'HF models'],
        ['Materials (XLB)', 'TCN-BiLSTM + China PMI', 'Copper Price, China PMI', '57–63%', 'ARIMA'],
        ['Consumer Discretionary (XLY)', 'XGBoost + Sentiment', 'Retail Sales, Savings Rate', '58–64%', 'Non-sentiment'],
        ['Real Estate / REITs (XLRE)', 'Shallow NN (1 layer)', 'EP Ratio, Income Return', 'R²-OOS 5.01%', 'Deep NNs (3+ layers)'],
        ['Utilities (XLU)', 'SARIMAX / Prophet', '10Y Treasury Yield', '60–66%', 'Momentum models'],
        ['Communication Services (XLC)', 'Transformer + NLP', 'Ad Revenue Cycle, Subs Data', '60–66%', 'ARIMA'],
        ['Semiconductors (SOXX)', 'LSTM + Supply Chain', 'Book-to-Bill Ratio, TSMC', '58–64%', 'Non-supply-chain']
    ],
    'ENERGY COMMODITIES': [
        ['Crude Oil (WTI/Brent)', 'FTDNN + GARCH', 'EIA Inventory, OPEC+', '53–59%', 'VAR / ARDL (proven worse)'],
        ['Natural Gas (Henry Hub)', 'SARIMA + GARCH', 'HDD/CDD, EIA Storage', '52–57%', 'ARIMA'],
        ['Coal (ICE / Newcastle)', 'XGBoost + Import Data', 'China Imports, Baltic Dry', '54–59%', 'ARIMA'],
        ['Refined Products (Gasoline/Diesel)', 'CNN + GARCH', 'Crack Spread, Inventory', '54–59%', 'Non-crack-spread models']
    ],
    'PRECIOUS & BASE METALS': [
        ['Gold (XAU / COMEX / MCX)', 'CNN-LSTM / BiGRU', 'US Real Yields, DXY, CB Buying', '62–68%', 'ARIMA'],
        ['Silver (XAG / COMEX / MCX)', 'BiGRU', 'Gold/Silver Ratio, Solar PMI', '60–66%', 'VAR'],
        ['Platinum / Palladium', 'BiGRU / XGBoost + Geo Flags', 'Auto Sales, Russia Supply', '53–62%', 'Pure price models'],
        ['Copper (LME / COMEX)', 'TCN-BiLSTM', 'China PMI, LME Stocks', '57–63%', 'ARIMA'],
        ['Zinc / Aluminium / Nickel', 'BiGRU / XGBoost + Energy Cost', 'Energy Cost, LME Stocks', '53–60%', 'SARIMA'],
        ['Lead / Tin', 'SARIMAX / XGBoost + Supply', 'Auto Production, Export Permits', '52–61%', 'Complex DL'],
        ['Iron Ore (SGX / DCE)', 'TCN-BiLSTM + China Steel', 'China Steel Output, PMI', '55–61%', 'Non-China models']
    ],
    'GLOBAL AGRICULTURAL COMMODITIES': [
        ['Wheat / Corn / Rice (CME)', 'TCN-XGBoost', 'USDA WASDE, Rainfall', 'MAPE 5.3%', 'ARIMA (MAPE 8.9%)'],
        ['Soybean / Palm Oil', 'SARIMAX + XGBoost', 'USDA S&D, ENSO, Biodiesel', '57–63%', 'Linear models'],
        ['Coffee / Cocoa / Sugar / Cotton', 'LSTM + Weather NLP', 'Origin Weather, Crop Reports', '53–62%', 'VAR (crisis fails)'],
        ['Livestock / Dairy (CME)', 'SARIMAX + Feed Cost', 'Corn Price, USDA Inventories', '55–60%', 'Non-seasonal models']
    ],
    'INDIA AGRICULTURAL COMMODITIES': [
        ['Jeera / Turmeric / Coriander', 'Prophet + Export Data', 'Acreage, Export Demand', '56–63%', 'Global spice models'],
        ['Chana / Pulses', 'Prophet + Policy Flags', 'Australia Crop, Import Duty', '56–61%', 'Non-policy models'],
        ['Onion / Tomato / Potato', 'Prophet + Mandi Arrivals', 'Mandi Data, Cold Storage', '55–62%', 'Non-India models'],
        ['Mustard / Groundnut / Soybean', 'SARIMAX + MSP Data', 'MSP Announcement, Palm Oil', '55–60%', 'ARIMA'],
        ['Guar / Castor / Cotton India', 'XGBoost + US Rig Count / China', 'Rig Count (Guar), China Demand', '55–62%', 'Domestic-only models'],
        ['Wheat / Rice India (Physical)', 'Prophet + FCI/Govt Data', 'FCI Stocks, Export Policy', '55–62%', 'Global grain models']
    ],
    'FOREX PAIRS': [
        ['EUR/USD · GBP/USD · USD/JPY (Majors)', 'ALFA (Attention-LSTM)', 'Rate Differential, CB NLP Tone', '63–73%', 'Simple ARIMA'],
        ['USD/INR (INR Pair)', 'GRU-LSTM Hybrid', 'FII Flows, RBI Intervention', '62–68%', 'Non-India models'],
        ['AUD/USD · CAD/USD · NZD/USD', 'GRU (30 timestep)', 'Iron Ore/Crude, China PMI', '60–66%', 'BiLSTM'],
        ['EM FX (MXN/ZAR/TRY/BRL/CNY)', 'XGBoost / Gradient Boosting', 'Political Risk, Carry Trade', '57–64%', 'Models w/o political risk']
    ],
    'BONDS · REITs · FIXED INCOME': [
        ['US Treasury Yield (10Y)', 'Random Forest / GRU', 'Fed Rate, Core CPI, GDP', 'R²=0.576', 'Deep NNs (over-param)'],
        ['US REITs (XLRE)', 'Neural Net (1 hidden layer)', 'EP Ratio, Income Return', 'R²-OOS 5.01%', 'Deep NNs (3+ layers)'],
        ['India G-Secs', 'GRU / Random Forest', 'RBI Rate, Fiscal Deficit', '62–68%', 'ARIMA'],
        ['Corporate Bonds (HY / IG)', 'LSTM (HY) / RF (IG)', 'VIX, Moody\'s Spread', '58–65%', 'Non-credit models']
    ]
}

def get_category_color(category_name):
    """Return the color scheme for a given category."""
    category_map = {
        'INDIAN EXCHANGES': 'indian_exchanges',
        'US EXCHANGES': 'us_exchanges',
        'EUROPEAN EXCHANGES': 'european_exchanges',
        'ASIAN EXCHANGES': 'asian_exchanges',
        'CRYPTO': 'crypto',
        'INDIAN SECTORS (NSE)': 'indian_sectors',
        'GLOBAL SECTORS (S&P 500 / GICS)': 'global_sectors',
        'ENERGY COMMODITIES': 'energy_commodities',
        'PRECIOUS & BASE METALS': 'precious_metals',
        'GLOBAL AGRICULTURAL COMMODITIES': 'global_agriculture',
        'INDIA AGRICULTURAL COMMODITIES': 'india_agriculture',
        'FOREX PAIRS': 'forex',
        'BONDS · REITs · FIXED INCOME': 'bonds_reits'
    }
    return COLOR_SCHEMES.get(category_map.get(category_name, 'indian_exchanges'))

def create_table_with_category(category_name, data, styles):
    """Create a table for a specific category with colored header."""
    color_scheme = get_category_color(category_name)
    
    # Prepare data with header
    table_data = [
        ['Asset / Exchange / Sector', 'Best Model', 'Top Feature', 'Dir. Acc. / MAPE', 'Avoid']
    ]
    table_data.extend(data)
    
    # Calculate column widths
    col_widths = [2.5*inch, 2*inch, 2.5*inch, 1.5*inch, 2*inch]
    
    # Create table
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    
    # Style the table
    table_style = TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), color_scheme['header_bg']),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        
        # All cells
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 7),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Alternating row colors
        ('BACKGROUND', (0, 1), (-1, -1), color_scheme['bg']),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [color_scheme['bg'], colors.white]),
        
        # Borders
        ('GRID', (0, 0), (-1, -1), 0.5, color_scheme['border']),
        ('BOX', (0, 0), (-1, -1), 1, color_scheme['border']),
        
        # Padding
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ])
    
    table.setStyle(table_style)
    return table

def create_conclusion_page(styles):
    """Create the conclusion page with the universal principle."""
    color_scheme = COLOR_SCHEMES['conclusion']
    
    # Create conclusion content
    content = []
    
    # Title
    title_style = ParagraphStyle(
        'ConclusionTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=color_scheme['header_bg'],
        alignment=TA_CENTER,
        spaceAfter=20
    )
    content.append(Paragraph("THE UNIVERSAL PRINCIPLE", title_style))
    content.append(Spacer(1, 0.2*inch))
    
    # Main principle
    principle_style = ParagraphStyle(
        'PrincipleText',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#1a237e'),
        alignment=TA_CENTER,
        spaceAfter=15,
        leading=16
    )
    content.append(Paragraph(
        "Across All 50+ Asset Categories, the same finding emerges:",
        principle_style
    ))
    content.append(Spacer(1, 0.1*inch))
    
    # Key insight
    insight_style = ParagraphStyle(
        'InsightText',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#bf360c'),
        alignment=TA_CENTER,
        spaceAfter=15,
        leading=18,
        fontName='Helvetica-Bold'
    )
    content.append(Paragraph(
        "Domain-Specific Feature Engineering > Model Architecture",
        insight_style
    ))
    content.append(Spacer(1, 0.1*inch))
    
    # Examples
    examples_style = ParagraphStyle(
        'ExamplesText',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.black,
        alignment=TA_LEFT,
        spaceAfter=10,
        leading=14,
        leftIndent=20
    )
    content.append(Paragraph(
        "• A well-featured XGBoost with USFDA calendar events beats a Transformer trained only on price/volume for pharma stocks.",
        examples_style
    ))
    content.append(Paragraph(
        "• A SARIMA with EIA storage data beats LSTM for natural gas.",
        examples_style
    ))
    content.append(Paragraph(
        "• A Random Forest with mandi arrival data beats any global model for India agri commodities.",
        examples_style
    ))
    content.append(Spacer(1, 0.2*inch))
    
    # Final message
    final_style = ParagraphStyle(
        'FinalText',
        parent=styles['Normal'],
        fontSize=12,
        textColor=color_scheme['header_bg'],
        alignment=TA_CENTER,
        spaceAfter=10,
        leading=16,
        fontName='Helvetica-Bold'
    )
    content.append(Paragraph(
        "Know your asset's DNA first — then choose your model.",
        final_style
    ))
    content.append(Spacer(1, 0.1*inch))
    
    content.append(Paragraph(
        "The feature set is the moat; the model is just the execution layer.",
        final_style
    ))
    
    # Border box
    table_data = [[content]]
    box_table = Table(table_data, colWidths=[7*inch])
    box_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), color_scheme['bg']),
        ('BOX', (0, 0), (-1, -1), 2, color_scheme['border']),
        ('ROUNDEDCORNERS', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
        ('LEFTPADDING', (0, 0), (-1, -1), 20),
        ('RIGHTPADDING', (0, 0), (-1, -1), 20),
    ])
    box_table.setStyle(box_style)
    
    return box_table

def create_pdf(filename='asset_summary_complete.pdf'):
    """Generate the complete PDF with all asset categories."""
    # Create document
    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(A4),
        rightMargin=0.3*inch,
        leftMargin=0.3*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=COLOR_SCHEMES['header']['bg'],
        alignment=TA_CENTER,
        spaceAfter=5
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=15
    )
    
    category_style = ParagraphStyle(
        'CategoryTitle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=COLOR_SCHEMES['header']['bg'],
        alignment=TA_LEFT,
        spaceAfter=5,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    # Style for timing note
    timing_style = ParagraphStyle(
        'TimingNote',
        parent=styles['Normal'],
        fontSize=7,
        textColor=colors.HexColor('#555555'),
        alignment=TA_LEFT,
        spaceAfter=3,
        fontName='Helvetica-Oblique'
    )
    
    # Build content
    story = []
    
    # Title
    story.append(Paragraph("COMPLETE SUMMARY TABLE", title_style))
    story.append(Paragraph("All 50+ Asset Categories — Best Model, Key Feature, Accuracy, Avoid", subtitle_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Header line
    line_table = Table([['']], colWidths=[9.5*inch])
    line_table.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 2, COLOR_SCHEMES['header']['bg']),
    ]))
    story.append(line_table)
    story.append(Spacer(1, 0.1*inch))
    
    # Add each category
    for category, data in ASSET_DATA.items():
        # Category title
        story.append(Paragraph(category, category_style))
        
        # Add market timing note if available
        timing_text = EXCHANGE_TIMINGS.get(category)
        if timing_text:
            story.append(Paragraph(timing_text, timing_style))
        
        # Table
        table = create_table_with_category(category, data, styles)
        story.append(table)
        story.append(Spacer(1, 0.2*inch))
    
    # Add page break before conclusion
    story.append(PageBreak())
    
    # Conclusion page
    conclusion = create_conclusion_page(styles)
    story.append(conclusion)
    
    # Build PDF
    doc.build(story)
    print(f"PDF generated: {filename}")

if __name__ == "__main__":
    create_pdf()