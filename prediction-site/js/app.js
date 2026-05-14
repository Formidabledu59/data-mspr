const API_URL = "http://127.0.0.1:8000/predict";

const form = document.getElementById("predictionForm");

const populationInput = document.getElementById("population");
const inscritsInput = document.getElementById("inscrits");

let predictionChart = null;

populationInput.addEventListener("input", () => {

    inscritsInput.max = populationInput.value;

    if (parseInt(inscritsInput.value) > parseInt(populationInput.value)) {
        inscritsInput.value = populationInput.value;
    }
});

form.addEventListener("submit", async (e) => {

    e.preventDefault();

    const errorBox = document.getElementById("errorBox");
    errorBox.innerHTML = "";

    const annee = parseInt(document.getElementById("annee").value);
    const population = parseFloat(document.getElementById("population").value);
    const inscrits = parseFloat(document.getElementById("inscrits").value);
    const taux_chomage = parseFloat(document.getElementById("taux_chomage").value);
    const taux_infraction = parseFloat(document.getElementById("taux_infraction").value);

    if (inscrits > population) {
        errorBox.innerHTML =
            "Le nombre d'inscrits ne peut pas dépasser la population.";
        return;
    }

    const payload = {
        annee: annee,
        tour: 1,
        inscrits: inscrits,
        population: population,
        taux_chomage: taux_chomage,
        taux_infraction_pour_mille: taux_infraction
    };

    try {

        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.error) {
            errorBox.innerHTML = data.error;
            return;
        }

        document.getElementById("results").classList.remove("hidden");

        document.getElementById("winner").innerText =
            data.gagnant_famille_predite;

        const eg = Math.round(data.predictions.voix_EG_predit);
        const g = Math.round(data.predictions.voix_G_predit);
        const c = Math.round(data.predictions.voix_C_predit);
        const d = Math.round(data.predictions.voix_D_predit);
        const ed = Math.round(data.predictions.voix_ED_predit);

        document.getElementById("voix_EG").innerText = eg;
        document.getElementById("voix_G").innerText = g;
        document.getElementById("voix_C").innerText = c;
        document.getElementById("voix_D").innerText = d;
        document.getElementById("voix_ED").innerText = ed;

        document.getElementById("total").innerText =
            Math.round(data.total_voix_predites);

        createChart(eg, g, c, d, ed);

    } catch (error) {

        errorBox.innerHTML =
            "Impossible de contacter l'API FastAPI.";

        console.error(error);
    }

});

function createChart(eg, g, c, d, ed) {

    const ctx = document.getElementById("predictionChart");

    if (predictionChart) {
        predictionChart.destroy();
    }

    predictionChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: [
                "Extrême gauche",
                "Gauche",
                "Centre",
                "Droite",
                "Extrême droite"
            ],
            datasets: [{
                data: [eg, g, c, d, ed],
                backgroundColor: [
                    "#ff0000",
                    "#ffd000",
                    "#ff8800",
                    "#2563eb",
                    "#9333ea" 
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}