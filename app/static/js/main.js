"use strict";

/* =========================================================
   THEME (initial theme is applied pre-paint in base.html)
========================================================= */

const html = document.documentElement;
const themeToggle = document.getElementById("theme-toggle");

function applyTheme(theme) {
    html.dataset.theme = theme;
    localStorage.setItem("theme", theme);
}

themeToggle?.addEventListener("click", () => {
    applyTheme(html.dataset.theme === "dark" ? "light" : "dark");
});


/* =========================================================
   MOBILE NAVIGATION
========================================================= */

const mobileMenuButton = document.getElementById("mobile-menu-button");
const navLinks = document.getElementById("nav-links");

function setMenu(open) {
    navLinks.classList.toggle("open", open);
    mobileMenuButton.setAttribute("aria-expanded", String(open));
}

if (mobileMenuButton && navLinks) {
    mobileMenuButton.addEventListener("click", () => {
        setMenu(!navLinks.classList.contains("open"));
    });
    navLinks.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => setMenu(false));
    });
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") setMenu(false);
    });
}


/* =========================================================
   SCROLL REVEAL
========================================================= */

const revealItems = document.querySelectorAll(".reveal");

if ("IntersectionObserver" in window) {
    // Anything already on screen stays visible: only below-the-fold content animates.
    const fold = window.innerHeight;
    revealItems.forEach((el) => {
        if (el.getBoundingClientRect().top < fold) el.classList.add("visible");
    });
    html.classList.add("reveal-ready");

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target);
                }
            });
        },
        { rootMargin: "0px 0px -8% 0px" }
    );
    revealItems.forEach((el, i) => {
        if (el.classList.contains("visible")) return;
        el.style.transitionDelay = `${(i % 4) * 60}ms`;
        observer.observe(el);
    });
}


/* =========================================================
   BLOG: INSTANT SEARCH (server-side search is the fallback)
========================================================= */

const searchInput = document.querySelector("[data-blog-search]");
const postList = document.querySelector("[data-post-list]");
const emptyState = document.querySelector("[data-empty]");

if (searchInput && postList) {
    const cards = postList.querySelectorAll("[data-search]");

    searchInput.addEventListener("input", () => {
        const terms = searchInput.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
        let visible = 0;

        cards.forEach((card) => {
            const match = terms.every((t) => card.dataset.search.includes(t));
            card.hidden = !match;
            if (match) {
                card.classList.add("visible");
                visible += 1;
            }
        });

        if (emptyState) emptyState.hidden = visible > 0;
    });
}


/* =========================================================
   POST: ACTIVE TABLE-OF-CONTENTS LINK
========================================================= */

const tocLinks = document.querySelectorAll(".post-toc a");

if (tocLinks.length && "IntersectionObserver" in window) {
    const byId = new Map([...tocLinks].map((a) => [decodeURIComponent(a.hash.slice(1)), a]));

    const tocObserver = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                tocLinks.forEach((a) => a.classList.remove("active"));
                byId.get(entry.target.id)?.classList.add("active");
            });
        },
        { rootMargin: "-80px 0px -70% 0px" }
    );

    byId.forEach((_, id) => {
        const heading = document.getElementById(id);
        if (heading) tocObserver.observe(heading);
    });
}


/* =========================================================
   PROJECTS: INSTANT FILTER (links + select still work without JS)
========================================================= */

const projectFilter = document.querySelector("[data-project-filter]");
const projectList = document.querySelector("[data-project-list]");

if (projectFilter && projectList) {
    const cards = [...projectList.querySelectorAll(".project-card")];
    const chips = [...projectFilter.querySelectorAll("[data-domain]")];
    const techSelect = projectFilter.querySelector("[data-tech-select]");
    const countEl = document.querySelector("[data-result-count]");
    const emptyEl = document.querySelector("[data-empty]");
    const total = countEl ? countEl.textContent.match(/of (\d+)/)?.[1] : null;
    const params = new URLSearchParams(location.search);

    // Server may have pre-filtered; reload all cards only if needed.
    const serverFiltered = params.has("domain") || params.has("tech");

    function apply(domain, tech) {
        let shown = 0;
        cards.forEach((card) => {
            const okDomain = !domain || card.dataset.domain === domain;
            const okTech = !tech || card.dataset.tech.split("|").includes(tech.toLowerCase());
            card.hidden = !(okDomain && okTech);
            if (!card.hidden) {
                card.classList.add("visible");
                shown += 1;
            }
        });
        chips.forEach((chip) => {
            const active = chip.dataset.domain === domain;
            chip.classList.toggle("active", active);
            if (active) chip.setAttribute("aria-current", "true");
            else chip.removeAttribute("aria-current");
        });
        if (countEl && total) countEl.textContent = `Showing ${shown} of ${total} projects`;
        if (emptyEl) emptyEl.hidden = shown > 0;

        const next = new URLSearchParams();
        if (domain) next.set("domain", domain);
        if (tech) next.set("tech", tech);
        history.replaceState(null, "", next.toString() ? `?${next}` : location.pathname);
    }

    if (!serverFiltered) {
        let domain = "";
        chips.forEach((chip) => {
            chip.addEventListener("click", (e) => {
                e.preventDefault();
                domain = chip.dataset.domain;
                apply(domain, techSelect?.value || "");
            });
        });
        techSelect?.addEventListener("change", () => apply(domain, techSelect.value));
    } else {
        // Pre-filtered page: fall back to normal navigation for a full result set.
        techSelect?.addEventListener("change", () => projectFilter.submit());
    }
}


/* =========================================================
   KEYBOARD: "/" focuses blog search
========================================================= */

document.addEventListener("keydown", (e) => {
    if (e.key !== "/" || !searchInput) return;
    const tag = document.activeElement?.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    e.preventDefault();
    searchInput.focus();
});
