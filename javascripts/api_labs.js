/* Інтерактивні лабораторії для уроків про API (урок 33).
   На сторінці блок <div class="api-lab" data-lab="methods|pagination|status"></div>
   перетворюється на навчальну симуляцію. Сервер не потрібен: усі відповіді — модель,
   що повторює поведінку навчального Meteo API (meteo_api/app.py). */
(function () {
  "use strict";

  var OBS_URL = "/api/v1/stations/34504/observations/2024-09-02T21:00Z";
  var COLL_URL = "/api/v1/stations/34504/observations";
  var OBS = { time: "2024-09-02T21:00Z", temperature: 21.4, pressure: 999.6 };

  function json(value) {
    return JSON.stringify(value, null, 2);
  }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function statusClass(code) {
    if (code < 300) return "api-lab__status--ok";
    if (code < 400) return "api-lab__status--info";
    return "api-lab__status--error";
  }

  /* ---------- 1. Методи HTTP ---------- */

  var METHODS = {
    GET: {
      url: OBS_URL,
      scenarios: [
        { label: "спостереження існує", status: 200, text: "OK", body: OBS,
          note: "GET лише читає. Повтори його хоч сто разів — стан сервера не зміниться. Тому GET безпечний, ідемпотентний, і його відповідь можна кешувати." },
        { label: "спостереження немає", status: 404, text: "Not Found",
          body: { detail: "спостереження 34504 на 2024-09-02T21:00Z немає" },
          note: "Ресурсу з такою адресою немає — 404. Клієнт з raise_for_status() зупиниться одразу, а не впаде пізніше з KeyError." }
      ]
    },
    POST: {
      url: COLL_URL,
      body: { time: "2024-09-02T21:00Z", temperature: 21.4, pressure: 999.6 },
      scenarios: [
        { label: "нове спостереження", status: 201, text: "Created", headers: "Location: " + OBS_URL, body: OBS,
          note: "POST надіслано на колекцію: «опрацюй ці дані». У нашому API це означає «додай спостереження». Адресу нового ресурсу сервер повертає в заголовку Location." },
        { label: "таке вже є", status: 409, text: "Conflict",
          body: { detail: "спостереження 34504 на 2024-09-02T21:00Z вже є" },
          note: "Другий такий самий POST не створив дубль: запит суперечить поточному стану — 409. POST не ідемпотентний, тому сервер мусить сам вирішити, що робити з повтором." },
        { label: "температура 95 °C", status: 422, text: "Unprocessable Content",
          requestBody: { time: "2024-09-02T21:00Z", temperature: 95 },
          body: { detail: [{ loc: ["body", "temperature"], msg: "Input should be less than or equal to 60" }] },
          note: "Запит зрозумілий, але дані не пройшли перевірку — 422. Тіло пояснює, яке поле й чому." }
      ]
    },
    PATCH: {
      url: OBS_URL,
      body: { temperature: 21.1 },
      scenarios: [
        { label: "спостереження існує", status: 200, text: "OK",
          body: { time: "2024-09-02T21:00Z", temperature: 21.1, pressure: 999.6 },
          note: "PATCH змінив лише передане поле. Тиск лишився як був." },
        { label: "спостереження немає", status: 404, text: "Not Found",
          body: { detail: "спостереження 34504 на 2024-09-02T21:00Z немає" },
          note: "Змінювати нічого — 404." },
        { label: "температура −300 °C", status: 422, text: "Unprocessable Content",
          requestBody: { temperature: -300 },
          body: { detail: [{ loc: ["body", "temperature"], msg: "Input should be greater than or equal to -80" }] },
          note: "Часткова зміна теж перевіряється: −300 °C — 422." }
      ]
    },
    PUT: {
      url: OBS_URL,
      body: { time: "2024-09-02T21:00Z", temperature: 21.1, pressure: 1000.2 },
      contract: "У Meteo API методу PUT немає. Тут — навчальний контракт: «PUT надсилає повне представлення спостереження, неповне відхиляється».",
      scenarios: [
        { label: "повне представлення", status: 200, text: "OK",
          body: { time: "2024-09-02T21:00Z", temperature: 21.1, pressure: 1000.2 },
          note: "PUT каже: «стан ресурсу має стати ось таким». Сервер замінив спостереження цілком." },
        { label: "лише температура", status: 422, text: "Unprocessable Content",
          requestBody: { temperature: 21.1 },
          body: { detail: "PUT потребує повного представлення: бракує pressure" },
          note: "Що робити з полями, яких немає в тілі PUT, HTTP не визначає — це вирішує контракт API. Тут неповне тіло відхиляється. Інший API міг би скинути пропущені поля до значень за замовчуванням. Для зміни одного поля є PATCH." },
        { label: "ресурсу ще немає", status: 201, text: "Created",
          headers: "Location: " + OBS_URL,
          body: { time: "2024-09-02T21:00Z", temperature: 21.1, pressure: 1000.2 },
          note: "Якщо контракт дозволяє, PUT може й створити ресурс за адресою, яку обрав клієнт. Тут вона природна: станція + строк." }
      ]
    },
    DELETE: {
      url: OBS_URL,
      scenarios: [
        { label: "перший запит", status: 204, text: "No Content", body: null,
          note: "Видалено. Повертати нічого — 204, тіла немає." },
        { label: "той самий запит удруге", status: 404, text: "Not Found",
          body: { detail: "спостереження 34504 на 2024-09-02T21:00Z немає" },
          note: "Код змінився, але стан сервера той самий: спостереження немає. Саме це й означає «DELETE ідемпотентний»: повтор не робить нічого нового." }
      ]
    }
  };

  function methodsLab(root) {
    var current = "GET";
    var scenarioIndex = 0;

    root.appendChild(el("div", "api-lab__title", "Лабораторія: методи HTTP"));
    root.appendChild(el("p", "api-lab__hint", "Обери метод і ситуацію та подивись, який запит піде на сервер і що він відповість. Спершу спробуй передбачити код відповіді. Тіла відповідей скорочені до кількох полів."));

    var methodBar = el("div", "api-lab__bar");
    var scenarioBar = el("div", "api-lab__bar");
    var contract = el("p", "api-lab__contract");
    var panes = el("div", "api-lab__panes");
    var reqBox = el("div", "api-lab__pane");
    var resBox = el("div", "api-lab__pane");
    var note = el("p", "api-lab__note");
    panes.appendChild(reqBox);
    panes.appendChild(resBox);
    root.appendChild(methodBar);
    root.appendChild(scenarioBar);
    root.appendChild(contract);
    root.appendChild(panes);
    root.appendChild(note);

    Object.keys(METHODS).forEach(function (name) {
      var button = el("button", "api-lab__btn api-lab__btn--method", name);
      button.type = "button";
      button.addEventListener("click", function () {
        current = name;
        scenarioIndex = 0;
        render();
      });
      methodBar.appendChild(button);
    });

    function render() {
      var spec = METHODS[current];
      var scenario = spec.scenarios[scenarioIndex];

      Array.prototype.forEach.call(methodBar.children, function (b) {
        b.classList.toggle("is-active", b.textContent === current);
      });
      scenarioBar.innerHTML = "";
      spec.scenarios.forEach(function (s, i) {
        var b = el("button", "api-lab__btn" + (i === scenarioIndex ? " is-active" : ""), s.label);
        b.type = "button";
        b.addEventListener("click", function () {
          scenarioIndex = i;
          render();
        });
        scenarioBar.appendChild(b);
      });
      contract.textContent = spec.contract || "";
      contract.style.display = spec.contract ? "" : "none";

      reqBox.innerHTML = "";
      reqBox.appendChild(el("div", "api-lab__label", "HTTP-запит"));
      var body = scenario.requestBody || spec.body;
      var reqText = current + " " + spec.url + (body ? "\nContent-Type: application/json\n\n" + json(body) : "");
      reqBox.appendChild(el("pre", "api-lab__code", reqText));

      resBox.innerHTML = "";
      resBox.appendChild(el("div", "api-lab__label", "HTTP-відповідь"));
      resBox.appendChild(el("div", "api-lab__status " + statusClass(scenario.status), scenario.status + " " + scenario.text));
      var resText = (scenario.headers ? scenario.headers + "\n\n" : "") +
        (scenario.body === null ? "(тіла немає)" : json(scenario.body));
      resBox.appendChild(el("pre", "api-lab__code", resText));

      note.textContent = scenario.note;
    }

    render();
  }

  /* ---------- 2. Пагінація ---------- */

  var PAGE_DATA = [11.2, 10.4, 12.9, 17.5, 20.1, 19.3, 15.8, 13.0].map(function (t, i) {
    var hour = String(i * 3).padStart(2, "0");
    return { time: "2026-09-20T" + hour + ":00Z", temperature: t };
  });

  function paginationLab(root) {
    var limit = 3;
    var offset = 0;
    var path = "/api/v1/stations/99001/observations";

    root.appendChild(el("div", "api-lab__title", "Лабораторія: пагінація"));
    root.appendChild(el("p", "api-lab__hint", "Станція «Навчальна», 8 спостережень. Зміни limit і погортай сторінки. Стеж за полем next: коли воно стане null?"));

    var bar = el("div", "api-lab__bar");
    bar.appendChild(el("span", "api-lab__label", "limit:"));
    [2, 3, 5, 10].forEach(function (value) {
      var b = el("button", "api-lab__btn", String(value));
      b.type = "button";
      b.dataset.limit = value;
      b.addEventListener("click", function () {
        limit = value;
        offset = 0;
        render();
      });
      bar.appendChild(b);
    });
    var nav = el("div", "api-lab__bar");
    var prev = el("button", "api-lab__btn", "← попередня");
    var next = el("button", "api-lab__btn", "наступна (за next) →");
    prev.type = next.type = "button";
    prev.addEventListener("click", function () { offset = Math.max(0, offset - limit); render(); });
    next.addEventListener("click", function () { if (offset + limit < PAGE_DATA.length) { offset += limit; render(); } });
    nav.appendChild(prev);
    nav.appendChild(next);

    var reqBox = el("pre", "api-lab__code");
    var resBox = el("pre", "api-lab__code");
    root.appendChild(bar);
    root.appendChild(nav);
    root.appendChild(el("div", "api-lab__label", "HTTP-запит"));
    root.appendChild(reqBox);
    root.appendChild(el("div", "api-lab__label", "HTTP-відповідь: 200 OK"));
    root.appendChild(resBox);

    function render() {
      Array.prototype.forEach.call(bar.querySelectorAll("button"), function (b) {
        b.classList.toggle("is-active", Number(b.dataset.limit) === limit);
      });
      var hasNext = offset + limit < PAGE_DATA.length;
      prev.disabled = offset === 0;
      next.disabled = !hasNext;
      reqBox.textContent = "GET " + path + "?limit=" + limit + "&offset=" + offset;
      resBox.textContent = json({
        items: PAGE_DATA.slice(offset, offset + limit),
        total: PAGE_DATA.length,
        limit: limit,
        offset: offset,
        next: hasNext ? path + "?offset=" + (offset + limit) + "&limit=" + limit : null
      });
    }

    render();
  }

  /* ---------- 3. Тренажер статус-кодів ---------- */

  var CODES = ["200", "201", "202", "204", "404", "409", "422"];
  var SITUATIONS = [
    { text: "POST додав нове спостереження", answer: "201",
      why: "201 Created + заголовок Location з адресою нового спостереження." },
    { text: "GET …/34504/observations?hour=3: станція є, але о 03:00 спостережень немає", answer: "200",
      why: "Колекція існує, фільтр просто нічого не знайшов: 200 і порожній список items. 404 тут збрехав би, що немає самої колекції." },
    { text: "GET /api/v1/stations/99999: станції з таким номером немає", answer: "404",
      why: "Немає ресурсу за цією адресою — 404." },
    { text: "POST спостереження з температурою 95 °C", answer: "422",
      why: "Запит зрозумілий, дані не пройшли перевірку — 422 (деякі API повертають 400)." },
    { text: "POST спостереження на строк, який уже є", answer: "409",
      why: "Запит суперечить поточному стану ресурсу — 409 Conflict." },
    { text: "DELETE спостереження виконано", answer: "204",
      why: "Успіх, а повертати нічого — 204 No Content." },
    { text: "POST /imports: імпорт прийнято, але він триватиме хвилини", answer: "202",
      why: "202 Accepted + адреса задачі, за якою клієнт перевірить стан пізніше." }
  ];

  function statusLab(root) {
    root.appendChild(el("div", "api-lab__title", "Тренажер: який код повернути?"));
    root.appendChild(el("p", "api-lab__hint", "Для кожної ситуації обери код. Підказка з'явиться після вибору."));
    var score = el("p", "api-lab__note");
    var solved = 0;

    SITUATIONS.forEach(function (s) {
      var row = el("div", "api-lab__quiz");
      row.appendChild(el("div", "api-lab__question", s.text));
      var bar = el("div", "api-lab__bar");
      var feedback = el("div", "api-lab__feedback");
      var done = false;
      CODES.forEach(function (code) {
        var b = el("button", "api-lab__btn", code);
        b.type = "button";
        b.addEventListener("click", function () {
          if (done) return;
          if (code === s.answer) {
            done = true;
            solved += 1;
            b.classList.add("is-right");
            feedback.textContent = "Так. " + s.why;
            score.textContent = "Розв'язано: " + solved + " з " + SITUATIONS.length;
          } else {
            b.classList.add("is-wrong");
            b.disabled = true;
            feedback.textContent = "Не зовсім — подумай ще.";
          }
        });
        bar.appendChild(b);
      });
      row.appendChild(bar);
      row.appendChild(feedback);
      root.appendChild(row);
    });
    root.appendChild(score);
  }

  var LABS = { methods: methodsLab, pagination: paginationLab, status: statusLab };

  function init() {
    document.querySelectorAll(".api-lab[data-lab]").forEach(function (root) {
      if (root.dataset.ready) return;
      var lab = LABS[root.dataset.lab];
      if (!lab) return;
      root.dataset.ready = "1";
      root.innerHTML = "";
      lab(root);
    });
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);           // Material з instant-навігацією
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
