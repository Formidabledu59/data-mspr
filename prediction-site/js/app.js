const form = document.getElementById("prediction-form");
const resultDiv = document.getElementById("result");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
        annee: parseInt(document.getElementById("annee").value),
        tour: parseInt(document.getElementById("tour").value),
        inscrits: parseFloat(document.getElementById("inscrits").value),
        exprimes: parseFloat(document.getElementById("exprimes").value),
        population: parseFloat(document.getElementById("population").value),
        taux_chomage: parseFloat(document.getElementById("taux_chomage").value),
        taux_infraction_pour_mille: parseFloat(document.getElementById("taux_infraction").value)
    };

    resultDiv.innerHTML = "Chargement...";

    try {

        const response = await fetch("http://127.0.0.1:8000/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.prediction_voix_ED !== undefined) {

            resultDiv.innerHTML = `
                ${data.prediction_voix_ED.toFixed(0)} voix prédites
            `;

        } else {

            resultDiv.innerHTML = `
                Erreur API
            `;

            console.error(data);
        }

    } catch (error) {

        resultDiv.innerHTML = `
            Impossible de contacter l'API
        `;

        console.error(error);
    }
});