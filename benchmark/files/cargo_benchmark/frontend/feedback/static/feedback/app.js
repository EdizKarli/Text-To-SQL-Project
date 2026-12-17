// Small helpers for the Ask and Answer pages. Everything also works without JavaScript.
document.addEventListener("DOMContentLoaded", function () {
  var ask = document.getElementById("ask-form");
  if (ask) {
    // Show only the table list of the chosen schema.
    var showSchema = function () {
      var chosen = ask.querySelector("input[name=variant]:checked");
      document.querySelectorAll("[data-schema]").forEach(function (el) {
        el.hidden = !chosen || el.dataset.schema !== chosen.value;
      });
    };
    ask.querySelectorAll("input[name=variant]").forEach(function (r) { r.addEventListener("change", showSchema); });
    showSchema();

    // While the model works (10-30 s), disable the button and count the seconds.
    ask.addEventListener("submit", function () {
      var button = ask.querySelector("button[type=submit]");
      var wait = document.getElementById("ask-wait");
      setTimeout(function () { button.disabled = true; button.textContent = "Asking…"; }, 0);
      if (wait) {
        wait.hidden = false;
        var start = Date.now();
        setInterval(function () {
          wait.querySelector("span").textContent = Math.round((Date.now() - start) / 1000);
        }, 1000);
      }
    });
  }

  var feedback = document.getElementById("feedback-form");
  if (feedback) {
    // The reason and the fixed SQL are only asked for a thumbs down.
    var showDown = function () {
      var chosen = feedback.querySelector("input[name=rating]:checked");
      feedback.querySelectorAll("[data-down-only]").forEach(function (el) {
        el.hidden = !(chosen && chosen.value === "down");
      });
    };
    feedback.querySelectorAll("input[name=rating]").forEach(function (r) { r.addEventListener("change", showDown); });
    showDown();
  }
});
