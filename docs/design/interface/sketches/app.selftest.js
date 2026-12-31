/* Presses the controls of a sketch page and says whether each did what it should. Loaded only when a page is
   opened with #selftest at the end of its address; ../builder/selftest.py runs it in Edge and reads the result,
   which is written on the page's body as data-selftest. Nothing it does is kept. */
(function () {
  "use strict";

  var problems = [];
  var checks = 0;

  function check(what, holds) {
    checks += 1;
    if (!holds) problems.push(what);
  }
  function all(selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  }
  function words(selector) {
    var element = document.querySelector(selector);
    return element ? element.textContent : "";
  }
  function notesInBar() {
    var found = /(\d+) notes?/.exec(words("[data-unsent]"));
    return found ? Number(found[1]) : 0;
  }
  function type(area, text) {
    area.value = text;
    area.dispatchEvent(new Event("input", { bubbles: true }));
  }

  window.confirm = function () { return true; };

  try {
    var forms = all("form[data-ask]");
    var tray = document.querySelector("[data-mine]");
    if (forms.length && tray) {
      forms[0].querySelector("input[type=radio]").click();
      check("a choice is listed", all("li", tray).length === 1);
      check("its card says answered", /answered/.test(forms[0].closest(".ask").querySelector("[data-state]").textContent));
      type(forms[0].querySelector("textarea[name=note]"), "selftest note");
      check("a note on an answer is listed", /selftest note/.test(tray.textContent));

      var box = document.querySelector("#decided [data-note]");
      box.querySelector("[data-do=note]").click();
      box.querySelector(".entry textarea").value = "selftest aside";
      box.querySelector(".entry .go").click();
      check("a kept note shows beside its thing", /selftest aside/.test(box.textContent));
      check("a kept note is listed", /selftest aside/.test(tray.textContent));
      check("the bar counts 1 answer, 2 notes", /1 answer, 2 notes/.test(words("[data-unsent]")));

      document.querySelector("[data-do=picks]").click();
      check("every question is answered after taking Claude's picks", all("li:not(.n)", tray).length === forms.length);
      check("the owner's own choice is kept", forms[0].querySelector("input[type=radio]").checked);

      document.querySelector("[data-do=copy]").click();
      var out = document.querySelector("[data-out]").value;
      check("the text to copy has every answer", out.split("My choice:").length - 1 === forms.length);
      check("the text to copy has both notes", /selftest note/.test(out) && /selftest aside/.test(out));

      box.querySelector(".mynote button").click();
      check("a removed note is gone", !/selftest aside/.test(tray.textContent));
      document.querySelector("[data-do=clear]").click();
      check("clearing empties the list", all("li", tray).length === 0);
      check("clearing unchecks every choice", !document.querySelector("form[data-ask] input:checked"));
    }

    if (forms.length && !tray) {
      /* A question on a page of the work, away from the desk: the choice is kept and counted in the bar. */
      var stands = forms[0].closest(".ask").querySelector("[data-state]");
      check("a question nobody has answered says how it stands", stands.textContent === stands.dataset.rest);
      forms[0].querySelector("input[type=radio]").click();
      check("a choice on a page of the work marks its card answered", /answered/.test(forms[0].closest(".ask").querySelector("[data-state]").textContent));
      type(forms[0].querySelector("textarea[name=note]"), "selftest note");
      check("the bar counts 1 answer, 1 note", /1 answer, 1 note/.test(words("[data-unsent]")));
      var line = forms[0].querySelector("[data-send]");
      check("a kept choice says where it is sent from", !line.hidden && /Send what is kept \(1\)/.test(line.textContent));
    }

    var tries = all("[data-add]");
    if (tries.length) {
      /* A pairing pressed on the page goes into the choice the owner fills, and comes out when pressed again. */
      var filled = document.querySelector("form[data-ask=" + tries[0].dataset.add + "]");
      var own = filled.querySelector("input[data-own]");
      tries[0].click();
      check("a pairing pressed is taken into the choice the owner fills",
        own.checked && filled.querySelector("[data-own-list]").textContent.indexOf(tries[0].dataset.item) >= 0);
      check("a pairing pressed says it is chosen", /chosen/.test(tries[0].textContent));
      tries[0].click();
      check("a pairing pressed again is taken out", !own.checked && !/chosen/.test(tries[0].textContent));
    }

    var search = document.querySelector("[data-filter]");
    if (search) {
      var rows = all("[data-row], table.docs tbody tr");
      type(search, "hub");
      var shown = rows.filter(function (row) { return !row.hidden; });
      check("a search hides some rows and keeps some", shown.length > 0 && shown.length < rows.length);
      check("every row kept has the word", shown.every(function (row) { return /hub/i.test(row.textContent); }));
      type(search, "");
      check("an empty search shows every row", rows.every(function (row) { return !row.hidden; }));
    }

    var small = document.querySelector(".page .notes.tiny");
    if (small) {
      var had = notesInBar();
      small.querySelector("[data-do=note]").click();
      small.querySelector(".entry textarea").value = "selftest small note";
      small.querySelector(".entry .go").click();
      check("a note on one row, step or cell shows beside it", /selftest small note/.test(small.textContent));
      check("a note on one row, step or cell is counted in the bar", notesInBar() === had + 1);
    }

    var given = document.querySelector(".ask.answered form:not([data-ask])");
    if (given) {
      check("a question shown as it was answered cannot be changed", all("input[type=radio]", given).every(function (input) { return input.disabled; }));
      check("a question shown as it was answered keeps nothing", !/answer/.test(words("[data-unsent]")));
    }

    var place = document.querySelector(".top [data-note]");
    var before = notesInBar();
    place.querySelector("[data-do=note]").click();
    place.querySelector(".entry textarea").value = "selftest page note";
    place.querySelector(".entry .go").click();
    check("a note on the page is counted in the bar", notesInBar() === before + 1);
  } catch (err) {
    problems.push("the test itself stopped: " + err.message);
  }

  document.body.setAttribute("data-selftest", problems.length ? "FAILED: " + problems.join("; ") : "passed, " + checks + " checks");
})();
