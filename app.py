from flask import Flask, render_template, request, jsonify
from google import genai
from dotenv import load_dotenv
from flask import send_from_directory

import os
import json
import re

# ==========================================
# LOAD ENV
# ==========================================

load_dotenv()

app = Flask(__name__)

# ==========================================
# GEMINI
# ==========================================

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise Exception("GOOGLE_API_KEY belum diatur.")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-2.5-flash"

# ==========================================
# FORMAT RUPIAH
# ==========================================

def rupiah(n):

    try:

        n = int(n)

        return f"Rp{n:,}".replace(",", ".")

    except:

        return str(n)

# ==========================================
# AMBIL ANGKA
# ==========================================

def extract_number(text):

    angka = re.sub(r"[^\d]", "", text)

    return int(angka) if angka else 0

# ==========================================
# PROMPT
# ==========================================

def build_prompt(modal, bidang, target):

    return f"""
Anda adalah konsultan bisnis profesional Indonesia.

Berikan SATU ide bisnis terbaik.

DATA

Modal : {modal}

Bidang : {bidang}

Target : {target}

Jawaban HARUS berupa JSON valid.

{{
"nama_bisnis":"",
"deskripsi":"",
"estimasi_modal":"",
"strategi_promosi":"",
"potensi_keuntungan":"",
"target_penjualan":"",
"break_even_point":"",
"swot":{{
"strength":"",
"weakness":"",
"opportunity":"",
"threat":""
}}
}}

Tidak boleh ada markdown.
Tidak boleh ada penjelasan.
"""

# ==========================================
# HOME
# ==========================================
@app.route("/robots.txt")
def robots():
    return send_from_directory(app.root_path, "robots.txt")


@app.route("/sitemap.xml")
def sitemap():
    return send_from_directory(app.root_path, "sitemap.xml")

@app.route("/")
def home():

    return render_template("index.html")

# ==========================================
# GENERATE
# ==========================================

@app.route("/generate", methods=["POST"])
def generate():

    try:

        data = request.get_json()

        modal = data.get("modal", "").strip()
        bidang = data.get("bidang", "").strip()
        target = data.get("target", "").strip()

        if modal == "" or bidang == "" or target == "":

            return jsonify({

                "success": False,

                "message": "Semua data wajib diisi."

            }),400

        modal_int = extract_number(modal)

        prompt = build_prompt(

            modal,

            bidang,

            target

        )

        response = client.models.generate_content(

            model=MODEL,

            contents=prompt

        )

        hasil = response.text.strip()

        hasil = hasil.replace("```json","")

        hasil = hasil.replace("```","").strip()

        match = re.search(r"\{[\s\S]*\}", hasil)

        if not match:

            raise Exception("JSON tidak ditemukan.")

        business = json.loads(match.group())

        swot = business.get("swot",{})

        business["estimasi_modal"] = rupiah(modal_int)

        if business.get("potensi_keuntungan","")=="":
            business["potensi_keuntungan"]="Rp1.000.000 - Rp3.000.000"

        if business.get("target_penjualan","")=="":
            business["target_penjualan"]="30 pelanggan / bulan"

        if business.get("break_even_point","")=="":
            business["break_even_point"]="2-4 bulan"

        return jsonify({

            "success":True,

            "business":{

                "nama_bisnis":business.get("nama_bisnis","-"),

                "deskripsi":business.get("deskripsi","-"),

                "estimasi_modal":business.get("estimasi_modal","-"),

                "strategi_promosi":business.get("strategi_promosi","-"),

                "potensi_keuntungan":business.get("potensi_keuntungan","-"),

                "target_penjualan":business.get("target_penjualan","-"),

                "break_even_point":business.get("break_even_point","-"),

                "swot":{

                    "strength":swot.get("strength","-"),

                    "weakness":swot.get("weakness","-"),

                    "opportunity":swot.get("opportunity","-"),

                    "threat":swot.get("threat","-")

                }

            }

        })

    except Exception as e:

        return jsonify({

            "success":False,

            "message":str(e)

        }),500

# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
