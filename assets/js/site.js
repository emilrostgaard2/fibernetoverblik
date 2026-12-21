/* fibernetoverblik.dk: "Vis alle" fjerner kun hidden. Intet hentes fra serveren. */
(function () {
  document.querySelectorAll(".vis-alle").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = document.getElementById(b.getAttribute("data-vis"));
      if (!t) return;
      t.querySelectorAll("tr[hidden]").forEach(function (r) {
        if (!r.hasAttribute("data-adr-skjult")) r.hidden = false;
      });
      b.remove();
    });
  });
})();
