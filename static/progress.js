document.addEventListener("DOMContentLoaded", () => {
    const diffCtx = document.getElementById("coding-difficulty-chart");
    if (diffCtx && typeof Chart !== "undefined") {
        const labels = ["Easy", "Medium", "Hard"];
        const data = labels.map((l) => Number(CODING_BY_DIFF[l] || 0));

        new Chart(diffCtx, {
            type: "bar",
            data: {
                labels,
                datasets: [
                    {
                        label: "Problems Solved",
                        data,
                        backgroundColor: ["#22c55e", "#f97316", "#a855f7"],
                    },
                ],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 },
                    },
                },
            },
        });
    }

    const pieCtx = document.getElementById("skill-pie-chart");
    if (pieCtx && typeof Chart !== "undefined") {
        const labels = ["Coding", "Aptitude", "Communication"];
        const data = [
            Number(SKILL_SCORES.coding || 0),
            Number(SKILL_SCORES.aptitude || 0),
            Number(SKILL_SCORES.communication || 0),
        ];

        new Chart(pieCtx, {
            type: "pie",
            data: {
                labels,
                datasets: [
                    {
                        data,
                        backgroundColor: ["#22c55e", "#38bdf8", "#f97316"],
                    },
                ],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: { color: "#e5e7eb" },
                    },
                },
            },
        });
    }

    const heatmap = document.getElementById("activity-heatmap");
    const monthSelect = document.getElementById("month-select");
    if (heatmap) {
        function renderMonthHeatmap(yearMonth) {
            const [year, month] = yearMonth.split("-").map(Number);
            const firstDay = new Date(year, month - 1, 1);
            const lastDay = new Date(year, month, 0).getDate();
            const startWeekday = firstDay.getDay();

            heatmap.innerHTML = "";

            const monthActivity = {};
            let maxCount = 1;
            for (let d = 1; d <= lastDay; d++) {
                const key = `${year}-${String(month).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
                const count = Number(ACTIVITY[key] || 0);
                monthActivity[d] = count;
                if (count > maxCount) maxCount = count;
            }

            const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
            weekdays.forEach((w) => {
                const lbl = document.createElement("div");
                lbl.className = "heatmap-weekday-label";
                lbl.textContent = w;
                heatmap.appendChild(lbl);
            });

            for (let i = 0; i < startWeekday; i++) {
                const empty = document.createElement("div");
                empty.className = "heatmap-cell heatmap-cell-empty";
                heatmap.appendChild(empty);
            }

            for (let d = 1; d <= lastDay; d++) {
                const count = monthActivity[d];
                const key = `${year}-${String(month).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
                const div = document.createElement("div");
                div.className = "heatmap-cell";
                div.title = `${key}: ${count} activities`;
                const intensity = maxCount ? count / maxCount : 0;
                const alpha = 0.15 + intensity * 0.7;
                div.style.backgroundColor =
                    count === 0 ? "rgba(15,23,42,0.7)" : `rgba(34,197,94,${alpha})`;
                const dayLabel = document.createElement("span");
                dayLabel.className = "heatmap-day-num";
                dayLabel.textContent = d;
                div.appendChild(dayLabel);
                heatmap.appendChild(div);
            }
        }

        renderMonthHeatmap(monthSelect ? monthSelect.value : new Date().toISOString().slice(0, 7));
        if (monthSelect) {
            monthSelect.addEventListener("change", () => renderMonthHeatmap(monthSelect.value));
        }
    }
});

