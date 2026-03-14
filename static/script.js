document.addEventListener("DOMContentLoaded", () => {
    const scoreData = document.getElementById("score-data");
    if (!scoreData) return;

    const coding = Number(scoreData.dataset.coding || 0);
    const aptitude = Number(scoreData.dataset.aptitude || 0);
    const communication = Number(scoreData.dataset.communication || 0);
    const interview = Number(scoreData.dataset.interview || 0);

    const maxScore = Math.max(coding, aptitude, communication, interview, 1);

    const setBar = (idValue, cls, score) => {
        const valElem = document.getElementById(idValue);
        const barElem = document.querySelector(`.bar-fill.${cls}`);
        if (!valElem || !barElem) return;
        valElem.textContent = score.toString();
        const pct = (score / maxScore) * 100;
        barElem.style.width = `${pct}%`;
    };

    setBar("coding-value", "coding", coding);
    setBar("aptitude-value", "aptitude", aptitude);
    setBar("communication-value", "communication", communication);
    setBar("interview-value", "interview", interview);

    const pfCoding = document.getElementById("pf-coding");
    const pfApt = document.getElementById("pf-aptitude");
    const pfComm = document.getElementById("pf-communication");
    const pfInt = document.getElementById("pf-interview");

    if (pfCoding && pfApt && pfComm && pfInt) {
        pfCoding.value = coding;
        pfApt.value = aptitude;
        pfComm.value = communication;
        pfInt.value = interview;
    }

    const predictForm = document.getElementById("predict-form");
    if (predictForm) {
        predictForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const payload = {
                coding_score: coding,
                aptitude_score: aptitude,
                communication_score: communication,
                interview_score: interview,
            };

            try {
                const res = await fetch("/predict", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload),
                });

                if (!res.ok) {
                    throw new Error("Network error");
                }

                const data = await res.json();
                const card = document.getElementById("result-card");
                if (card) card.style.display = "block";

                document.getElementById("res-label").textContent = data.placement_label;
                document.getElementById("res-score").textContent = data.readiness_score;
                document.getElementById("res-prob").textContent = data.probability;
                document.getElementById("res-weak").textContent =
                    (data.weak_skills || []).join(", ") || "None";

                const list = document.getElementById("res-suggestions");
                list.innerHTML = "";
                (data.suggestions || []).forEach((s) => {
                    const li = document.createElement("li");
                    li.textContent = s;
                    list.appendChild(li);
                });

                card.scrollIntoView({ behavior: "smooth" });
            } catch (err) {
                alert("Prediction failed: " + err.message);
            }
        });
    }
});

