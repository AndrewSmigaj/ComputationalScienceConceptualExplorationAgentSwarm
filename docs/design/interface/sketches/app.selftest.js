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

    if (forms.length && !tray && forms[0].hasAttribute("data-force")) {
      /* A choice that stops something: in force from the press, never among what waits to be sent, undone by the choice that says how things stand. */
      var force = forms[0];
      var card = force.closest(".ask");
      var title = card.querySelector("[data-head]");
      var rest = title.textContent;
      var standing = force.querySelector("input[data-stands]");
      check("with nothing chosen, the choice that says how things stand is the one taken", standing.checked);
      force.querySelector("input[type=radio]:not([data-stands])").click();
      check("a choice that stops something is in force from the press", /in force since/.test(card.querySelector("[data-state]").textContent));
      check("its card says so in its heading", title.textContent !== rest && /nothing/i.test(title.textContent));
      check("it is not among what waits to be sent", !/answer/.test(words("[data-unsent]")));
      check("its line says it does not wait", /In force from the press/.test(force.querySelector("[data-send]").textContent));
      var follows = Array.prototype.slice.call(document.querySelectorAll("[data-force-hide], [data-force-show]"));
      var stopped = function (yes) {
        return follows.every(function (place) { return place.hidden === (place.hasAttribute("data-force-hide") ? yes : !yes); });
      };
      check("everything on the page that says how the yes stands now says it is stopped", follows.length > 3 && stopped(true));
      standing.click();
      check("and says it stands again once that is undone", stopped(false));
      check("the choice that says how things stand undoes it", card.querySelector("[data-state]").textContent === card.querySelector("[data-state]").dataset.rest && title.textContent === rest);
    }

    if (forms.length && !tray && !forms[0].hasAttribute("data-force")) {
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
      /* A collision not tried, pressed on the page, goes into the choice the owner fills, and comes out when pressed again. */
      var filled = document.querySelector("form[data-ask=" + tries[0].dataset.add + "]");
      var own = filled.querySelector("input[data-own]");
      tries[0].click();
      check("a collision pressed is taken into the choice the owner fills",
        own.checked && filled.querySelector("[data-own-list]").textContent.indexOf(tries[0].dataset.item) >= 0);
      check("a collision pressed says it is chosen", /chosen/.test(tries[0].textContent));
      var status = document.querySelector("[data-own-status]");
      check("the page says what is chosen and that the answer changed", status.textContent.indexOf(tries[0].dataset.item) >= 0 && /where it was/.test(status.textContent));
      tries[0].click();
      check("a collision pressed again is taken out", !own.checked && !/chosen/.test(tries[0].textContent));
    }

    var box = document.querySelector("[data-builder]");
    if (box) {
      /* A step is built from a start, techniques in order and, only with a frame collision, its domains. */
      var asked = document.querySelector("form[data-ask=" + box.dataset.builder + "]");
      var lentRow = box.querySelector("[data-b-domains]");
      var addStep = box.querySelector("[data-b-add]");
      check("a step with no technique cannot be added, and no domain is offered", addStep.disabled && lentRow.hidden);
      var other = all("[data-b-tech]:not([data-b-collision])", box)[0];
      other.click();
      check("a technique that is no frame collision brings no domain in", lentRow.hidden && !addStep.disabled);
      box.querySelector("[data-b-collision]").click();
      check("a frame collision offers the domains and waits for one", !lentRow.hidden && addStep.disabled);
      var lent = all("[data-b-domain]", box);
      lent[0].click();
      lent[1].click();
      check("two domains chosen close the third", lent[2].disabled && !addStep.disabled);
      check("the step is said in the order pressed, with the domains inside the collision",
        box.querySelector("[data-b-line]").textContent.indexOf(
          other.dataset.bTech + ", then " + box.dataset.collision + " (" + lent[0].dataset.bDomain + " × " + lent[1].dataset.bDomain + ")") >= 0);
      var starter = document.querySelector(".searchtree ul [data-start]");
      starter.click();
      check("a place in the tree becomes the start of the step", box.querySelector("[data-b-start]").value === starter.dataset.start);
      addStep.click();
      check("a built step goes into the choice the owner fills",
        asked.querySelector("input[data-own]").checked && asked.querySelector("[data-own-list]").textContent.indexOf(starter.dataset.start) >= 0);
      addStep.click();
      check("a built step pressed again is taken out", !asked.querySelector("input[data-own]").checked);
      box.querySelector("[data-b-collision]").click();
      check("taking the frame collision out takes its domains out", lentRow.hidden && !all("[data-b-domain].on", box).length);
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
    var strip = document.querySelector("[data-pagenote]");
    check("a note on the page is written under the bar", !!strip.querySelector(".entry textarea") && !place.querySelector(".entry"));
    strip.querySelector(".entry textarea").value = "selftest page note";
    strip.querySelector(".entry .go").click();
    check("a note on the page is counted in the bar", notesInBar() === before + 1);
    check("the strip under the bar closes when the note is kept", !strip.querySelector(".entry"));
  } catch (err) {
    problems.push("the test itself stopped: " + err.message);
  }

  document.body.setAttribute("data-selftest", problems.length ? "FAILED: " + problems.join("; ") : "passed, " + checks + " checks");
})();
