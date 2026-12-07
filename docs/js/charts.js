
function renderBoardAnalytics() {
    const simulation = data.simulation;

    document.getElementById("content").innerHTML = `
        <h1>Board Analytics</h1>

        <p>
            Explore how frequently players land on each
            Monopoly board space based on
            ${simulation.num_turns.toLocaleString()}
            simulated turns.
        </p>

        <div id="landing-chart"></div>
    `;

    const probabilities = simulation.landing_probabilities
        .map(p => p * 100);

    const trace = {
        x: simulation.board_names.map(
            (name, index) => `${index}: ${name}`
        ),
        y: probabilities,
        type: "bar",

        marker: {
            color: probabilities.map(p =>
                p > 2.5 ? "#386B48" : "#81947A"
            )
        },

        hovertemplate:
            "%{x}<br>Probability: %{y:.3f}%<extra></extra>"
    };

    const layout = {
        title: "Monopoly Landing Probabilities",

        paper_bgcolor: "#C8D9C1",
        plot_bgcolor: "#C8D9C1",

        font: {
            family: "Roboto Condensed, Arial",
            color: "#20251F",
            size: 14
        },

        height: 550,

        xaxis: {
            tickangle: -60,
            automargin: true
        },

        yaxis: {
            title: "Landing Probability (%)",
            gridcolor: "#A7BBA0"
        },

        shapes: [{
            type: "line",
            xref: "paper",
            x0: 0,
            x1: 1,
            y0: 2.5,
            y1: 2.5,
            line: {
                color: "#B91E28",
                width: 2,
                dash: "dash"
            }
        }],

        annotations: [{
            xref: "paper",
            x: 1,
            y: 2.5,
            text: "Uniform baseline (2.5%)",
            showarrow: false,
            yshift: 12
        }],

        margin: {
            l: 60,
            r: 30,
            t: 60,
            b: 150
        }
    };

    Plotly.newPlot(
        "landing-chart",
        [trace],
        layout,
        {
            responsive: true,
            displaylogo: false
        }
    );
}
