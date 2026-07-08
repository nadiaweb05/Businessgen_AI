
const form = document.getElementById("businessForm");
const resultBox = document.getElementById("resultBox");
const loadingBox = document.getElementById("loadingBox");
const statusBox = document.getElementById("statusBox");

const generateBtn = document.getElementById("generateBtn");
const copyBtn = document.getElementById("copyBtn");
const fillExampleBtn = document.getElementById("fillExampleBtn");

// =============================
// STATUS
// =============================

function showStatus(message, type = "success") {

    statusBox.innerHTML = message;

    statusBox.className = "status-box";

    statusBox.classList.add(
        type === "success" ? "status-success" : "status-error"
    );

    statusBox.classList.remove("hidden");

}

function hideStatus(){

    statusBox.classList.add("hidden");

}

// =============================
// LOADING
// =============================

function setLoading(isLoading){

    if(isLoading){

        loadingBox.classList.remove("hidden");

        generateBtn.disabled = true;

        generateBtn.innerHTML = "🤖 Sedang Menganalisis...";

    }else{

        loadingBox.classList.add("hidden");

        generateBtn.disabled = false;

        generateBtn.innerHTML = "🚀 Analisis Sekarang";

    }

}

// =============================
// FORMAT HASIL
// =============================

function tampilkanHasil(b){

    resultBox.innerHTML = `
    <div class="ai-card">

        <div class="ai-title">💼 Nama Bisnis</div>
        <p>${b.nama_bisnis}</p>

        <hr>

        <div class="ai-title">📝 Deskripsi</div>
        <p>${b.deskripsi}</p>

        <hr>

        <div class="ai-title">💰 Estimasi Modal</div>
        <p>${b.estimasi_modal}</p>

        <hr>

        <div class="ai-title">📢 Strategi Promosi</div>
        <p>${b.strategi_promosi}</p>

        <hr>

        <div class="ai-title">📈 Potensi Keuntungan</div>
        <p>${b.potensi_keuntungan}</p>

    </div>
    `;

}

// =============================
// SUBMIT
// =============================

form.addEventListener("submit", async function(e){

    e.preventDefault();

    hideStatus();

    const modal = document.getElementById("modal").value.trim();

    const bidang = document.getElementById("bidang").value.trim();

    const target = document.getElementById("target").value.trim();

    if(modal==="" || bidang==="" || target===""){

        showStatus("Semua data harus diisi.","error");

        return;

    }

    setLoading(true);

    resultBox.innerHTML="";

    try{

        const response = await fetch("/generate",{

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body:JSON.stringify({

                modal,

                bidang,

                target

            })

        });

        const data = await response.json();

        if(!response.ok){

            throw new Error(data.message);

        }

        if(!data.success){

            throw new Error(data.message);

        }

        tampilkanHasil(data.business);

        showStatus("Ide bisnis berhasil dibuat.");

    }

    catch(error){

        showStatus(error.message,"error");

    }

    finally{

        setLoading(false);

    }

});

// =============================
// COPY
// =============================

copyBtn.addEventListener("click",async()=>{

    const text=resultBox.innerText.trim();

    if(text===""){

        showStatus("Belum ada hasil.","error");

        return;

    }

    try{

        await navigator.clipboard.writeText(text);

        copyBtn.innerHTML="✅ Berhasil";

        showStatus("Berhasil disalin.");

        setTimeout(()=>{

            copyBtn.innerHTML="📋 Copy Hasil";

        },2000);

    }

    catch{

        showStatus("Gagal menyalin.","error");

    }

});

// =============================
// CONTOH
// =============================

fillExampleBtn.addEventListener("click",()=>{

    document.getElementById("modal").value="100000";

    document.getElementById("bidang").value="Produk Digital";

    document.getElementById("target").value="Mahasiswa";

    showStatus("Contoh berhasil diisi.");

});

// =============================
// ENTER
// =============================

document.querySelectorAll("input").forEach(input=>{

    input.addEventListener("keypress",(e)=>{

        if(e.key==="Enter"){

            e.preventDefault();

            form.requestSubmit();

        }

    });

});