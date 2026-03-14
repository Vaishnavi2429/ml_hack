(function() {
    var THEME_KEY = "theme";
    var getTheme = function() {
        return localStorage.getItem(THEME_KEY) || "dark";
    };
    var setTheme = function(theme) {
        theme = theme === "light" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", theme);
        localStorage.setItem(THEME_KEY, theme);
        return theme;
    };

    // Apply saved theme immediately (prevents flash)
    setTheme(getTheme());

    function createToggle() {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "theme-toggle secondary-btn";
        btn.title = "Toggle dark/light mode";
        btn.setAttribute("aria-label", "Toggle theme");
        btn.style.marginRight = "8px";
        function updateLabel() {
            btn.textContent = getTheme() === "dark" ? "\u263C Light" : "\u263E Dark";
        }
        updateLabel();
        btn.addEventListener("click", function() {
            var next = getTheme() === "dark" ? "light" : "dark";
            setTheme(next);
            updateLabel();
        });
        return btn;
    }

    function createCompeteBtn() {
        var a = document.createElement("a");
        a.href = "/compete";
        a.className = "compete-top-btn secondary-btn";
        a.textContent = "Compete";
        a.title = "Ongoing, upcoming & previous competitions";
        a.style.fontSize = "0.8rem";
        a.style.padding = "5px 10px";
        a.style.marginRight = "8px";
        return a;
    }

    function createSubscriptionBtn() {
        var a = document.createElement("a");
        a.href = "/subscription";
        a.className = "subscription-btn secondary-btn";
        a.textContent = "Subscription";
        a.title = "View subscription plans";
        a.style.fontSize = "0.8rem";
        a.style.padding = "5px 10px";
        a.style.marginRight = "8px";
        return a;
    }

    function injectToggle() {
        if (document.getElementById("theme-toggle-injected")) return;
        var right = document.querySelector(".top-bar-right");
        if (right) {
            var wrap = document.createElement("span");
            wrap.id = "theme-toggle-injected";
            wrap.style.display = "inline-flex";
            wrap.style.alignItems = "center";
            wrap.style.gap = "4px";
            wrap.appendChild(createCompeteBtn());
            wrap.appendChild(createSubscriptionBtn());
            wrap.appendChild(createToggle());
            right.insertBefore(wrap, right.firstChild);
        } else {
            var fixed = document.createElement("div");
            fixed.id = "theme-toggle-injected";
            fixed.style.cssText = "position:fixed;top:14px;right:14px;z-index:1000;display:flex;align-items:center;gap:6px;";
            fixed.appendChild(createCompeteBtn());
            fixed.appendChild(createSubscriptionBtn());
            fixed.appendChild(createToggle());
            document.body.appendChild(fixed);
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", injectToggle);
    } else {
        injectToggle();
    }
})();
