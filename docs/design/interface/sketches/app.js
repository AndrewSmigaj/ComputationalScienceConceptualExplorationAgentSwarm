/* Makes the choices and the notes of the sketches work. Hand-written, like app.css.

   Everything the owner chooses or notes is kept in this browser (localStorage) and nowhere else: nothing is sent.
   "Copy for Claude" writes it out as a short text for pasting into the conversation. Wherever something is
   kept, a line beside it says so and leads to the place it is sent from.
   A page opened with #demo at the end of its address shows an EXAMPLE state, which is not kept.
   A page opened with #used shows itself in use, for a picture: its folds open, a choice taken, a note being
   written. That is an EXAMPLE state too, and is not kept.
   A page opened with #selftest presses its own controls (app.selftest.js) and keeps nothing.
   A choice that stops something (a yes taken back, a hold) is in force from the press: its card says so at once
   and it is not counted with what waits to be sent. Nothing is built, so the sketch still keeps it here. */
(function () {
  "use strict";

  var KEY = "research-suite-sketch.desk.v1";
  var demo = location.hash === "#demo";
  var used = location.hash === "#used";
  var selftest = location.hash === "#selftest";
  var keeps = !demo && !used && !selftest; /* only a page opened plainly keeps what is chosen */
  var state = load();

  function load() {
    if (demo) {
      var example = document.getElementById("example-state");
      try { if (example) return JSON.parse(example.textContent); } catch (err) { /* an empty example then */ }
    } else if (keeps) {
      try {
        var kept = JSON.parse(localStorage.getItem(KEY));
        if (kept && kept.answers && kept.notes) return kept;
      } catch (err) { /* a browser that keeps nothing: the page still works until it is closed */ }
    }
    return { answers: {}, notes: [] };
  }

  function save() {
    if (!keeps) return;
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (err) { /* see load */ }
  }

  function all(selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  }

  function make(tag, css, text) {
    var element = document.createElement(tag);
    if (css) element.className = css;
    if (text) element.textContent = text;
    return element;
  }

  function stamp() {
    var months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    var at = new Date();
    var minutes = at.getMinutes();
    return at.getDate() + " " + months[at.getMonth()] + ", " + at.getHours() + ":" + (minutes < 10 ? "0" : "") + minutes;
  }

  function counted(number, word) {
    return number + " " + word + (number === 1 ? "" : "s");
  }

  /* What the owner picked from the page into a choice of their own. It counts only while that choice is the one taken. */
  function itemsOf(answer) {
    return answer && answer.items && answer.choice === answer.own ? answer.items : [];
  }

  function answers() {
    return Object.keys(state.answers).map(function (id) {
      var answer = state.answers[id];
      return { id: id, q: answer.q, choice: answer.choice, note: answer.note, items: itemsOf(answer), force: !!answer.force, at: answer.at };
    });
  }

  function keptCount() {
    return Object.keys(state.answers).length + state.notes.length;
  }

  /* A link to the one place things are sent from, saying how much waits there. */
  function sendLink() {
    var link = make("a", "", "Send what is kept (" + keptCount() + ")");
    link.href = "for-you.html#yours";
    return link;
  }

  /* ---------- a question with its choices ---------- */

  function showAsk(form) {
    var answer = state.answers[form.dataset.ask];
    var chosen = !!answer && !!answer.choice;
    var force = chosen && !!answer.force;
    all("input[type=radio]", form).forEach(function (input) {
      /* With nothing chosen, the choice that says how things stand is the one that shows as taken. */
      input.checked = chosen ? answer.choice === input.value : input.hasAttribute("data-stands");
    });
    var note = form.querySelector("textarea[name=note]");
    if (document.activeElement !== note) note.value = answer && answer.note ? answer.note : "";
    var card = form.closest(".ask");
    card.classList.toggle("answered", chosen);
    card.classList.toggle("inforce", force);
    var label = card.querySelector("[data-state]");
    if (label) label.textContent = force ? "in force since " + answer.at : chosen ? "answered · not sent" : answer ? "a note only · not sent" : label.dataset.rest;
    var head = card.querySelector("[data-head]");
    if (head) {
      if (!head.dataset.rest) head.dataset.rest = head.textContent;
      var taken = force ? form.querySelector("input[type=radio]:checked") : null;
      head.textContent = taken && taken.dataset.head ? taken.dataset.head : head.dataset.rest;
    }
    var line = form.querySelector("[data-send]");
    line.textContent = "";
    line.hidden = !answer;
    if (force) {
      var stands = form.querySelector("input[data-stands]");
      line.appendChild(make("b", "", "In force from the press. "));
      line.appendChild(document.createTextNode("It does not wait to be sent" + (stands ? ", and “" + stands.value + "” undoes it. " : ". ")));
      line.appendChild(make("span", "tag sketchy", "Sketch"));
      line.appendChild(document.createTextNode(" Nothing is built, so this is kept in the browser and reaches Claude with what you send: "));
      line.appendChild(sendLink());
    } else if (answer) {
      line.appendChild(document.createTextNode("Kept in this browser. Nothing reaches Claude until you send it: "));
      line.appendChild(sendLink());
    }
    showOwn(form, answer);
  }

  /* The choice the owner fills from the page: what they pressed is listed inside it, and each can be taken out again. */
  function showOwn(form, answer) {
    var list = form.querySelector("[data-own-list]");
    if (!list) return;
    var own = form.querySelector("input[data-own]");
    var items = answer && answer.items ? answer.items : [];
    list.textContent = "";
    if (!items.length) {
      if (own.checked) list.appendChild(make("em", "", "None chosen yet: press + on an empty place in the table below."));
      return;
    }
    items.forEach(function (item) { list.appendChild(ownItem(form, item)); });
  }

  /* One thing the owner pressed into a choice of their own, with the way to take it out again. */
  function ownItem(form, item) {
    var one = make("span", "ownitem", item);
    var drop = make("button", "", "×");
    drop.type = "button";
    drop.title = "Take this one out";
    drop.addEventListener("click", function (event) {
      event.preventDefault();
      toggleItem(form, item);
    });
    one.appendChild(drop);
    return one;
  }

  function toggleItem(form, item) {
    var own = form.querySelector("input[data-own]");
    var answer = state.answers[form.dataset.ask] || { q: form.dataset.q, choice: "", note: "" };
    var before = answer.items || [];
    var items = before.filter(function (other) { return other !== item; });
    if (items.length === before.length) items.push(item);
    answer.items = items;
    answer.own = own.value;
    if (items.length) {
      /* Pressing a step takes the owner's own choice. Where that replaces another choice, the page says so. */
      if (answer.choice && answer.choice !== own.value) answer.switched = answer.choice;
      answer.choice = own.value;
    } else if (answer.choice === own.value) {
      answer.choice = "";
      delete answer.switched;
    }
    if (!answer.choice && !answer.note) delete state.answers[form.dataset.ask];
    else state.answers[form.dataset.ask] = answer;
    save();
    show();
  }

  /* The places on a page that add to a choice of the owner's own: each says whether it is chosen. */
  function showAdds() {
    all("[data-add]").forEach(function (button) {
      var answer = state.answers[button.dataset.add];
      var on = !!answer && !!answer.items && answer.items.indexOf(button.dataset.item) >= 0;
      button.classList.toggle("on", on);
      button.textContent = on ? "✓ chosen" : "+";
    });
    /* Beside the place the steps are chosen in: what is chosen, and what that did to the answer above. */
    all("[data-own-status]").forEach(function (place) {
      var form = document.querySelector('form[data-ask="' + place.dataset.ownStatus + '"]');
      var answer = state.answers[place.dataset.ownStatus];
      var items = answer && answer.items ? answer.items : [];
      place.textContent = "";
      place.classList.toggle("has", items.length > 0);
      if (!items.length || !form) {
        place.textContent = place.dataset.none;
        return;
      }
      place.appendChild(make("b", "", "Chosen: "));
      items.forEach(function (item) { place.appendChild(ownItem(form, item)); });
      var said = answer.choice !== answer.own
        ? "Kept, but your answer above is “" + answer.choice + "”. These count only under “" + answer.own + "”."
        : "Your answer above is now “" + answer.own + "”" + (answer.switched ? ", where it was “" + answer.switched + "”." : ".");
      place.appendChild(make("span", "said", said));
    });
  }

  function keepAsk(form) {
    var chosen = form.querySelector("input[type=radio]:checked");
    /* The choice that says how things stand is no answer: taking it undoes the others. */
    if (chosen && chosen.hasAttribute("data-stands")) chosen = null;
    var note = form.querySelector("textarea[name=note]").value.trim();
    var before = state.answers[form.dataset.ask];
    if (!chosen && !note) delete state.answers[form.dataset.ask];
    else {
      var answer = { q: form.dataset.q, choice: chosen ? chosen.value : "", note: note };
      if (chosen && form.hasAttribute("data-force")) {
        answer.force = true;
        answer.at = before && before.force && before.choice === answer.choice ? before.at : stamp();
      }
      if (before && before.items && before.items.length) {
        answer.items = before.items;
        answer.own = before.own;
      }
      state.answers[form.dataset.ask] = answer;
    }
    save();
    show();
  }

  /* ---------- a note beside a thing ---------- */

  function showNotes(box) {
    var mine = state.notes.filter(function (note) { return note.where === box.dataset.note; });
    var button = box.querySelector("[data-do=note]");
    if (!button.dataset.label) button.dataset.label = button.textContent;
    button.textContent = button.dataset.label + (mine.length ? " · " + mine.length : "");
    box.classList.toggle("has", mine.length > 0);
    all(".mynote", box).forEach(function (old) { old.remove(); });
    mine.forEach(function (note) {
      var kept = make("div", "mynote");
      var words = make("span", "", note.text);
      words.appendChild(make("small", "", "Your note, " + note.at + " · not sent"));
      var drop = make("button", "", "×");
      drop.type = "button";
      drop.title = "Remove this note";
      drop.addEventListener("click", function () {
        state.notes = state.notes.filter(function (other) { return other !== note; });
        save();
        show();
      });
      kept.appendChild(words);
      kept.appendChild(drop);
      box.appendChild(kept);
    });
    if (mine.length) {
      var line = make("div", "mynote sendline small", "Kept in this browser, not sent. ");
      line.appendChild(sendLink());
      box.appendChild(line);
    }
  }

  function openNote(box) {
    /* A note on the whole page is written in a strip under the bar, so that it covers no heading. */
    var slot = box.closest(".top") ? document.querySelector("[data-pagenote]") : null;
    var home = slot || box;
    if (home.querySelector(".entry")) {
      home.querySelector(".entry textarea").focus();
      return;
    }
    var entry = make("div", "entry");
    var area = make("textarea");
    area.rows = 2;
    area.placeholder = "Your note to Claude";
    var keep = make("button", "btn small go", "Keep the note");
    var drop = make("button", "btn small quiet", "Cancel");
    keep.type = drop.type = "button";
    function close() {
      entry.remove();
      box.classList.remove("open");
    }
    keep.addEventListener("click", function () {
      var text = area.value.trim();
      if (text) state.notes.push({ where: box.dataset.note, text: text, at: stamp() });
      close();
      save();
      show();
    });
    drop.addEventListener("click", close);
    var buttons = make("div", "railacts");
    buttons.appendChild(keep);
    buttons.appendChild(drop);
    if (slot) entry.appendChild(make("b", "", "A note on this page"));
    entry.appendChild(area);
    entry.appendChild(buttons);
    entry.appendChild(make("small", "hint", "It is kept in this browser and listed on For you, ready to send with your answers."));
    if (slot) slot.appendChild(entry);
    else box.insertBefore(entry, box.querySelector(".mynote"));
    box.classList.add("open");
    area.focus();
  }

  /* ---------- what is chosen so far, and sending it ---------- */

  function showRail() {
    var given = answers();
    var total = given.length + state.notes.length;
    var pill = document.querySelector("[data-unsent]");
    if (pill) {
      var parts = [];
      var waiting = given.filter(function (answer) { return !!answer.choice && !answer.force; }).length;
      if (waiting) parts.push(counted(waiting, "answer"));
      var noted = state.notes.length + given.filter(function (answer) { return !!answer.note; }).length;
      if (noted) parts.push(counted(noted, "note"));
      pill.textContent = "◌ Not sent: " + parts.join(", ") + " · send";
      pill.title = "Kept in this browser. Open the place it is sent from.";
      pill.hidden = parts.length === 0;
    }
    var list = document.querySelector("[data-mine]");
    if (!list) return;
    list.textContent = "";
    given.forEach(function (answer) {
      var row = make("li");
      row.appendChild(make("b", "", answer.q));
      if (answer.choice) row.appendChild(make("span", "", "→ " + answer.choice + (answer.force ? " (in force since " + answer.at + ")" : "")));
      if (answer.items.length) row.appendChild(make("span", "", answer.items.join("; ")));
      if (answer.note) row.appendChild(make("em", "", "Note: " + answer.note));
      list.appendChild(row);
    });
    state.notes.forEach(function (note) {
      var row = make("li", "n");
      row.appendChild(make("b", "", "Note on " + note.where));
      row.appendChild(make("span", "", note.text));
      list.appendChild(row);
    });
    document.querySelector("[data-empty]").hidden = total > 0;
  }

  function asText() {
    var lines = ["My answers and notes from the sketches (" + stamp() + ")"];
    var number = 0;
    answers().forEach(function (answer) {
      number += 1;
      lines.push(number + ". [" + answer.id + "] " + answer.q);
      if (answer.choice) lines.push("   My choice: " + answer.choice + (answer.force ? " (in force since " + answer.at + ")" : ""));
      answer.items.forEach(function (item) { lines.push("   - " + item); });
      if (answer.note) lines.push("   My note: " + answer.note);
    });
    state.notes.forEach(function (note) {
      number += 1;
      lines.push(number + ". Note on " + note.where + ": " + note.text);
    });
    return number ? lines.join("\n") : "";
  }

  function copy() {
    var out = document.querySelector("[data-out]");
    var said = document.querySelector("[data-said]");
    var text = asText();
    said.hidden = false;
    if (!text) {
      said.textContent = "Nothing to copy yet: choose something, or leave a note.";
      out.hidden = true;
      return;
    }
    out.value = text;
    out.hidden = false;
    function copied() {
      said.textContent = "Copied. Paste it into the conversation with Claude.";
    }
    function byHand() {
      var done = false;
      out.focus();
      out.select();
      try { done = document.execCommand("copy"); } catch (err) { /* told below */ }
      if (done) copied();
      else said.textContent = "Select the text below, copy it, and paste it into the conversation with Claude.";
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(copied, byHand);
    else byHand();
  }

  function takePicks() {
    all("form[data-ask]").forEach(function (form) {
      var answer = state.answers[form.dataset.ask];
      var pick = form.querySelector("input[data-pick]");
      if (pick && !(answer && answer.choice)) {
        state.answers[form.dataset.ask] = { q: form.dataset.q, choice: pick.value, note: answer ? answer.note : "" };
      }
    });
    save();
    show();
  }

  function clear() {
    if (!window.confirm("Clear every choice and note kept in this browser?")) return;
    state = { answers: {}, notes: [] };
    save();
    show();
  }

  /* ---------- search within a page ---------- */

  function filter(input) {
    var words = input.value.toLowerCase().trim();
    all("[data-row], table.docs tbody tr").forEach(function (row) {
      row.hidden = words !== "" && row.textContent.toLowerCase().indexOf(words) < 0;
    });
  }

  /* ---------- wiring ---------- */

  /* Wherever a page says how a yes stands, it is drawn in two wordings; the one that fits is the one that shows. */
  function showStands() {
    all("[data-force-hide], [data-force-show]").forEach(function (place) {
      var answer = state.answers[place.dataset.forceHide || place.dataset.forceShow];
      var stopped = !!answer && !!answer.force && !!answer.choice;
      place.hidden = place.hasAttribute("data-force-hide") ? stopped : !stopped;
    });
  }

  function show() {
    all("form[data-ask]").forEach(showAsk);
    showStands();
    all("[data-note]").forEach(showNotes);
    showAdds();
    showBuilder();
    showRail();
  }

  function example() {
    all("form[data-ask]").forEach(function (form) {
      var fold = form.closest("details");
      if (fold && state.answers[form.dataset.ask]) fold.open = true;
    });
    say("EXAMPLE state: the answers and notes on this picture were filled in by the sketch");
  }

  /* The page as it looks in use: every fold open, the first choice of each question taken, one step chosen
     where the page offers them, one note kept and one being written. */
  function inUse() {
    all("details").forEach(function (fold) { fold.open = true; });
    all("form[data-ask]").forEach(function (form) {
      var first = form.querySelector("input[type=radio]:not([data-stands])");
      if (first) first.checked = true;
      keepAsk(form);
    });
    var tries = all("[data-add]");
    if (tries.length) addFrom(tries[0]);
    var box = builderOf();
    if (box) {
      /* One step built as an example: from the second idea, a frame collision of two domains, then one more technique. */
      box.querySelector("[data-b-start]").selectedIndex = 2;
      pressTech(box.querySelector("[data-b-collision]"));
      pressTech(all("[data-b-tech]", box)[0]);
      var lent = all("[data-b-domain]", box);
      lent[1].classList.add("on");
      lent[2].classList.add("on");
      showBuilder();
      addBuilt(box.querySelector("[data-b-add]"));
    }
    var boxes = all("[data-note]");
    if (boxes.length > 2) state.notes.push({ where: boxes[2].dataset.note, text: "EXAMPLE note: say this in plainer words.", at: stamp() });
    show();
    if (boxes.length) openNote(boxes[Math.min(1, boxes.length - 1)]);
    say("EXAMPLE state: the sketch opened every fold, took the first choice, kept one note and began another");
  }

  /* A step built from its parts: a start, techniques in the order pressed and, once a frame collision is among
     them, the domains it collides. A domain cannot be chosen without the collision that brings it in. */
  function builderOf() {
    return document.querySelector("[data-builder]");
  }

  function builtStep(box) {
    var collision = box.dataset.collision;
    var chain = all("[data-b-tech].on", box)
      .sort(function (one, other) { return one.dataset.order - other.dataset.order; })
      .map(function (chip) { return chip.dataset.bTech; });
    var collides = chain.indexOf(collision) >= 0;
    var domains = collides ? all("[data-b-domain].on", box).map(function (chip) { return chip.dataset.bDomain; }) : [];
    var start = box.querySelector("[data-b-start]").value;
    var said = chain.map(function (name) {
      return name === collision && domains.length ? name + " (" + domains.join(" × ") + ")" : name;
    });
    return {
      chain: chain,
      collides: collides,
      domains: domains,
      ready: chain.length > 0 && (!collides || domains.length > 0),
      words: "From " + start + ": " + said.join(", then "),
      key: [start, chain.slice().sort().join("+"), domains.slice().sort().join("+")].join("|")
    };
  }

  function showBuilder() {
    var box = builderOf();
    if (!box) return;
    var step = builtStep(box);
    box.querySelector("[data-b-domains]").hidden = !step.collides;
    box.querySelector("[data-b-need]").hidden = step.collides;
    if (!step.collides) all("[data-b-domain]", box).forEach(function (chip) { chip.classList.remove("on"); });
    var lent = all("[data-b-domain].on", box).length;
    all("[data-b-domain]", box).forEach(function (chip) { chip.disabled = lent >= 2 && !chip.classList.contains("on"); });
    var line = box.querySelector("[data-b-line]");
    line.textContent = "";
    line.classList.toggle("none", !step.chain.length);
    if (!step.chain.length) {
      line.textContent = line.dataset.none;
    } else {
      line.appendChild(make("b", "", "This step: "));
      line.appendChild(document.createTextNode(step.words));
      var tried = JSON.parse(box.dataset.tried)[step.key];
      if (step.collides && !step.domains.length) {
        line.appendChild(make("span", "was", "Choose one or two domains under 3: a frame collision needs something to collide."));
      } else if (tried) {
        line.appendChild(make("span", "was", "Tried already: " + tried + ". It can be tried again, and another picture may give another idea."));
      }
    }
    var answer = state.answers[box.dataset.builder];
    var chosen = !!answer && !!answer.items && answer.items.indexOf(step.words) >= 0;
    var add = box.querySelector("[data-b-add]");
    add.disabled = !step.ready;
    add.textContent = chosen ? "✓ Added. Take it out" : "Add this step";
  }

  function pressTech(chip) {
    var box = chip.closest("[data-builder]");
    if (chip.classList.toggle("on")) {
      chip.dataset.order = all("[data-b-tech].on", box).length;
    } else {
      var gone = Number(chip.dataset.order);
      delete chip.dataset.order;
      all("[data-b-tech].on", box).forEach(function (other) {
        if (Number(other.dataset.order) > gone) other.dataset.order = Number(other.dataset.order) - 1;
      });
    }
    showBuilder();
  }

  function addBuilt(button) {
    var box = button.closest("[data-builder]");
    var form = document.querySelector('form[data-ask="' + box.dataset.builder + '"]');
    var step = builtStep(box);
    if (form && step.ready) toggleItem(form, step.words);
  }

  /* A place in the tree becomes the start of the step being built. A page without the builder leads to the one that has it. */
  function startFrom(button) {
    var box = builderOf();
    if (!box) {
      location.href = "exploration.html#build";
      return;
    }
    box.querySelector("[data-b-start]").value = button.dataset.start;
    showBuilder();
    var card = box.closest(".card");
    card.scrollIntoView({ block: "center" });
    card.classList.add("flash");
    setTimeout(function () { card.classList.remove("flash"); }, 1200);
  }

  function addFrom(button) {
    var form = document.querySelector('form[data-ask="' + button.dataset.add + '"]');
    if (form) toggleItem(form, button.dataset.item);
  }

  /* A link to something folded away opens every fold round it, so that it never lands on a closed line. */
  function openTarget() {
    if (demo || used || selftest || location.hash.length < 2) return;
    var target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!target) return;
    for (var node = target; node; node = node.parentElement) {
      if (node.tagName === "DETAILS") node.open = true;
    }
    target.scrollIntoView();
  }

  function say(words) {
    var strip = document.querySelector(".sketch");
    if (strip) strip.appendChild(make("b", "", words));
  }

  document.addEventListener("DOMContentLoaded", function () {
    all("form[data-ask]").forEach(function (form) {
      form.addEventListener("submit", function (event) { event.preventDefault(); });
      form.addEventListener("change", function () { keepAsk(form); });
      form.addEventListener("input", function (event) {
        if (event.target.name === "note") keepAsk(form);
      });
    });
    all("[data-b-start]").forEach(function (select) {
      select.addEventListener("change", showBuilder);
    });
    all("[data-filter]").forEach(function (input) {
      input.addEventListener("input", function () { filter(input); });
    });
    document.addEventListener("click", function (event) {
      var add = event.target.closest("[data-add]");
      if (add) addFrom(add);
      var tech = event.target.closest("[data-b-tech]");
      if (tech) pressTech(tech);
      var lent = event.target.closest("[data-b-domain]");
      if (lent && !lent.disabled) {
        lent.classList.toggle("on");
        showBuilder();
      }
      var built = event.target.closest("[data-b-add]");
      if (built) addBuilt(built);
      var from = event.target.closest("[data-start]");
      if (from) {
        event.preventDefault();
        startFrom(from);
      }
      var button = event.target.closest("[data-do]");
      if (!button) return;
      var what = button.dataset.do;
      if (what === "note") openNote(button.closest("[data-note]"));
      else if (what === "copy") copy();
      else if (what === "picks") takePicks();
      else if (what === "clear") clear();
    });
    show();
    openTarget();
    window.addEventListener("hashchange", openTarget);
    if (demo) example();
    if (used) inUse();
    if (selftest) {
      var probe = make("script");
      probe.src = "app.selftest.js";
      document.head.appendChild(probe);
    }
  });
})();
