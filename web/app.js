/* Tàng Thư Vạn Giới — tương tác giao diện */
(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const body = document.body;
  const base = body.dataset.base || "";

  /* ---------- menu di động ---------- */
  const menuBtn = $("[data-menu]");
  const navLinks = $(".nav-links");
  if (menuBtn && navLinks) {
    const close = () => {
      navLinks.classList.remove("open");
      menuBtn.setAttribute("aria-expanded", "false");
      menuBtn.setAttribute("aria-label", "Mở menu");
    };
    menuBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = navLinks.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
      menuBtn.setAttribute("aria-label", open ? "Đóng menu" : "Mở menu");
    });
    navLinks.addEventListener("click", (e) => {
      if (e.target.closest("a")) close();
    });
    document.addEventListener("click", (e) => {
      if (!navLinks.contains(e.target) && !menuBtn.contains(e.target)) close();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") close();
    });
  }

  /* ---------- nút ngẫu nhiên ---------- */
  $$("[data-random]").forEach((el) => {
    el.addEventListener("click", (e) => {
      const ids = window.HSKH_IDS;
      if (!Array.isArray(ids) || !ids.length) return;
      e.preventDefault();
      const id = ids[Math.floor(Math.random() * ids.length)];
      window.location.href = base + "muc/" + id + ".html";
    });
  });

  /* ---------- nút lên đầu trang ---------- */
  const toTop = $("[data-to-top]");
  if (toTop) {
    const onScroll = () => toTop.classList.toggle("show", window.scrollY > 560);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    toTop.addEventListener("click", () =>
      window.scrollTo({ top: 0, behavior: "smooth" })
    );
  }

  /* ---------- toast ---------- */
  let toastTimer;
  function toast(message) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = message;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2200);
  }

  /* ---------- sao chép liên kết ---------- */
  $$("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const text = btn.dataset.copy || window.location.href;
      try {
        await navigator.clipboard.writeText(text);
      } catch {
        const input = document.createElement("textarea");
        input.value = text;
        input.style.position = "fixed";
        input.style.opacity = "0";
        document.body.appendChild(input);
        input.select();
        try {
          document.execCommand("copy");
        } catch {}
        input.remove();
      }
      btn.classList.add("copied");
      const old = btn.textContent;
      btn.textContent = "✓ Đã sao chép";
      toast("Đã sao chép liên kết hồ sơ");
      setTimeout(() => {
        btn.classList.remove("copied");
        btn.textContent = old;
      }, 1800);
    });
  });

  /* ---------- hiệu ứng xuất hiện ---------- */
  const revealEls = $$(".reveal-on-scroll");
  if (revealEls.length && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("in");
            io.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("in"));
  }

  /* ---------- ánh sáng giấy theo con trỏ (chỉ trên thẻ mục lục) ---------- */
  const specimen = $(".specimen");
  const finePointer = window.matchMedia("(pointer: fine)").matches;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (specimen && finePointer && !reduceMotion) {
    let frame = 0;
    specimen.addEventListener("pointermove", (e) => {
      if (frame) return;
      frame = requestAnimationFrame(() => {
        const r = specimen.getBoundingClientRect();
        specimen.style.setProperty("--mx", ((e.clientX - r.left) / r.width) * 100 + "%");
        specimen.style.setProperty("--my", ((e.clientY - r.top) / r.height) * 100 + "%");
        frame = 0;
      });
    });
  }

  /* ---------- thanh tiến độ đọc ở trang hồ sơ ---------- */
  const progress = $("[data-progress]");
  if (progress && body.classList.contains("detail-page")) {
    const updateProgress = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? window.scrollY / max : 0;
      progress.style.width = Math.min(100, Math.max(0, ratio * 100)) + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
    updateProgress();
  }

  /* ---------- thư viện: tìm kiếm + lọc ---------- */
  const grid = $("#library-grid");
  if (grid) {
    const cards = $$(".card", grid);
    const search = $("#search");
    const genre = $("#genre");
    const sort = $("#sort");
    const countEl = $("#result-count");
    const empty = $("#library-empty");
    const clearBtn = $("#clear-filters");
    const chips = $$("[data-filter-type]");

    const norm = (s) =>
      (s || "")
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/đ/g, "d")
        .replace(/\s+/g, " ")
        .trim();

    const validTypes = new Set(["all", ...chips.map((c) => c.dataset.filterType)]);
    const validGenres = new Set(["all", ...$$("option", genre).map((o) => o.value)]);
    const params = new URLSearchParams(window.location.search);

    const state = {
      q: params.get("q") || "",
      type: params.get("loai") || "all",
      genre: params.get("the_loai") || "all",
      sort: params.get("sort") || "default",
    };
    if (!validTypes.has(state.type)) state.type = "all";
    if (!validGenres.has(state.genre)) state.genre = "all";
    if (!["default", "type", "name", "examples"].includes(state.sort)) state.sort = "default";

    search.value = state.q;
    genre.value = state.genre;
    sort.value = state.sort;

    const syncChips = () => {
      chips.forEach((chip) =>
        chip.classList.toggle("active", chip.dataset.filterType === state.type)
      );
    };

    const syncUrl = () => {
      const p = new URLSearchParams();
      if (state.q) p.set("q", state.q);
      if (state.type !== "all") p.set("loai", state.type);
      if (state.genre !== "all") p.set("the_loai", state.genre);
      if (state.sort !== "default") p.set("sort", state.sort);
      const qs = p.toString();
      try {
        history.replaceState(null, "", window.location.pathname + (qs ? "?" + qs : ""));
      } catch {
        /* file:// hoặc môi trường chặn history — bỏ qua */
      }
    };

    const apply = () => {
      const q = norm(state.q);
      const terms = q ? q.split(" ") : [];
      const visible = [];

      cards.forEach((card) => {
        const haystack = card.dataset.search || norm(card.textContent);
        const words = terms.length ? haystack.split(" ") : [];
        const matchQ =
          !q || terms.every((term) => words.some((word) => word.startsWith(term)));
        const matchType =
          state.type === "all" || card.dataset.type === state.type;
        const matchGenre =
          state.genre === "all" ||
          (card.dataset.genres || "").split(" ").includes(state.genre);
        const show = matchQ && matchType && matchGenre;
        card.hidden = !show;
        if (show) visible.push(card);
      });

      const sorted = [...cards].sort((a, b) => {
        if (state.sort === "name")
          return a.dataset.name.localeCompare(b.dataset.name, "vi");
        if (state.sort === "examples")
          return Number(b.dataset.examples) - Number(a.dataset.examples);
        if (state.sort === "type")
          return (
            Number(a.dataset.typeOrder) - Number(b.dataset.typeOrder) ||
            Number(a.dataset.order) - Number(b.dataset.order)
          );
        return Number(a.dataset.order) - Number(b.dataset.order);
      });
      sorted.forEach((card) => grid.appendChild(card));

      if (countEl) {
        countEl.innerHTML =
          "Hiển thị <b>" +
          visible.length +
          "</b> / " +
          cards.length +
          " hồ sơ";
      }
      if (empty) empty.hidden = visible.length > 0;
      syncChips();
      syncUrl();
    };

    let debounce;
    search.addEventListener("input", () => {
      state.q = search.value;
      clearTimeout(debounce);
      debounce = setTimeout(apply, 90);
    });

    chips.forEach((chip) => {
      chip.addEventListener("click", () => {
        state.type = chip.dataset.filterType;
        apply();
      });
    });

    genre.addEventListener("change", () => {
      state.genre = genre.value;
      apply();
    });

    sort.addEventListener("change", () => {
      state.sort = sort.value;
      apply();
    });

    clearBtn?.addEventListener("click", () => {
      state.q = "";
      state.type = "all";
      state.genre = "all";
      state.sort = "default";
      search.value = "";
      genre.value = "all";
      sort.value = "default";
      apply();
      search.focus();
    });

    document.addEventListener("keydown", (e) => {
      const tag = (e.target.tagName || "").toLowerCase();
      const typing = tag === "input" || tag === "textarea" || tag === "select";
      if ((e.key === "/" && !typing) || ((e.metaKey || e.ctrlKey) && e.key === "k")) {
        e.preventDefault();
        search.focus();
        search.select();
      }
      if (e.key === "Escape" && document.activeElement === search) {
        search.blur();
      }
    });

    apply();
  }

  /* ---------- lưu hồ sơ (localStorage) ---------- */
  const SAVED_KEY = "ttvg:saved";

  function readSaved() {
    try {
      const raw = localStorage.getItem(SAVED_KEY);
      const data = raw ? JSON.parse(raw) : [];
      if (!Array.isArray(data)) return [];
      return data.filter(
        (entry) => entry && typeof entry.id === "string" && entry.id
      );
    } catch {
      return [];
    }
  }

  function writeSaved(list) {
    try {
      localStorage.setItem(SAVED_KEY, JSON.stringify(list));
      return true;
    } catch {
      toast("Không thể lưu trên trình duyệt này");
      return false;
    }
  }

  function updateSavedCounts() {
    const n = readSaved().length;
    $$("[data-saved-count]").forEach((el) => {
      el.textContent = String(n);
    });
  }

  function findSaved(list, id) {
    return list.find((entry) => entry.id === id);
  }

  /* nút "Đã lưu" trên thanh điều hướng */
  updateSavedCounts();

  /* bảng điều khiển trong trang chi tiết */
  const savePanel = $("[data-save-panel]");
  if (savePanel) {
    const id = savePanel.dataset.id;
    const toggle = $("[data-save-toggle]", savePanel);
    const noteWrap = $("[data-save-note-wrap]", savePanel);
    const noteInput = $("[data-save-note]", savePanel);
    const status = $("[data-save-status]", savePanel);

    const paint = () => {
      const entry = findSaved(readSaved(), id);
      const saved = Boolean(entry);
      toggle.textContent = saved ? "✓ Đã lưu · Bỏ lưu" : "Lưu hồ sơ";
      toggle.setAttribute("aria-pressed", String(saved));
      toggle.classList.toggle("saved", saved);
      noteWrap.hidden = !saved;
      if (saved && noteInput.value !== (entry.note || "")) {
        noteInput.value = entry.note || "";
      }
      if (status) {
        status.textContent = saved
          ? "Tự động lưu trên thiết bị này"
          : "Lưu để đọc lại trên thiết bị này";
      }
    };

    toggle?.addEventListener("click", () => {
      const list = readSaved();
      const entry = findSaved(list, id);
      if (entry) {
        writeSaved(list.filter((item) => item.id !== id));
        toast("Đã bỏ lưu hồ sơ");
      } else {
        list.push({ id, note: "", savedAt: new Date().toISOString() });
        if (writeSaved(list)) toast("Đã lưu hồ sơ");
      }
      updateSavedCounts();
      paint();
    });

    noteInput?.addEventListener("input", () => {
      const list = readSaved();
      const entry = findSaved(list, id);
      if (!entry) return;
      entry.note = noteInput.value;
      writeSaved(list);
      if (status) status.textContent = "Đã lưu ghi chú";
    });

    paint();
  }

  /* trang danh sách đã lưu */
  const savedList = $("[data-saved-list]");
  if (savedList) {
    const empty = $("[data-saved-empty]");
    const total = $("[data-saved-total]");
    let index = [];
    try {
      const raw = $("#saved-index")?.textContent || "[]";
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) index = parsed;
    } catch {
      index = [];
    }
    const byId = new Map(index.map((item) => [item.id, item]));

    const makeRow = (entry) => {
      const meta = byId.get(entry.id);
      const row = document.createElement("div");
      row.className = "saved-item";

      const swatch = document.createElement("span");
      swatch.className = "saved-swatch";
      swatch.setAttribute("aria-hidden", "true");
      if (meta?.accent) swatch.style.background = meta.accent;

      const main = document.createElement("div");
      main.className = "saved-main";

      const line = document.createElement("div");
      line.className = "saved-line";

      const link = document.createElement("a");
      link.href = base + "muc/" + encodeURIComponent(entry.id) + ".html";
      link.textContent = meta?.ten || entry.id;

      const code = document.createElement("span");
      code.className = "saved-code";
      code.textContent = meta?.so || "";

      line.append(link, code);

      const note = document.createElement("p");
      note.className = "saved-note" + (entry.note ? "" : " is-empty");
      note.textContent = entry.note || "Chưa có ghi chú";

      main.append(line, note);

      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "saved-remove";
      remove.dataset.savedRemove = entry.id;
      remove.setAttribute("aria-label", "Bỏ lưu " + (meta?.ten || entry.id));
      remove.textContent = "Bỏ lưu";

      row.append(swatch, main, remove);
      return row;
    };

    const paint = () => {
      const list = readSaved().slice().sort((a, b) => {
        const ta = Date.parse(a.savedAt) || 0;
        const tb = Date.parse(b.savedAt) || 0;
        return tb - ta;
      });
      savedList.replaceChildren(...list.map(makeRow));
      if (total) total.textContent = String(list.length);
      if (empty) empty.hidden = list.length > 0;
      updateSavedCounts();
    };

    savedList.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-saved-remove]");
      if (!btn) return;
      const id = btn.dataset.savedRemove;
      writeSaved(readSaved().filter((item) => item.id !== id));
      toast("Đã bỏ lưu hồ sơ");
      paint();
    });

    window.addEventListener("storage", (e) => {
      if (e.key === SAVED_KEY) paint();
    });

    paint();
  }

  window.addEventListener("storage", (e) => {
    if (e.key === SAVED_KEY) {
      updateSavedCounts();
      const panel = $("[data-save-panel]");
      if (!panel) return;
      const entry = findSaved(readSaved(), panel.dataset.id);
      const toggle = $("[data-save-toggle]", panel);
      const noteWrap = $("[data-save-note-wrap]", panel);
      const noteInput = $("[data-save-note]", panel);
      if (!toggle || !noteWrap || !noteInput) return;
      toggle.textContent = entry ? "✓ Đã lưu · Bỏ lưu" : "Lưu hồ sơ";
      toggle.setAttribute("aria-pressed", String(Boolean(entry)));
      toggle.classList.toggle("saved", Boolean(entry));
      noteWrap.hidden = !entry;
      if (entry && noteInput.value !== (entry.note || "")) {
        noteInput.value = entry.note || "";
      }
    }
  });
})();
