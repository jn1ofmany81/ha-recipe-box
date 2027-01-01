const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const CSS = `<style>
ha-card{padding:16px;font-size:1.15rem;line-height:1.5}
input,button{font:inherit;padding:10px;border-radius:8px;border:1px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color)}
input{width:100%;box-sizing:border-box}
.row{display:block;width:100%;text-align:left;margin-top:8px}
.cols{display:flex;flex-wrap:wrap;gap:0 32px}.cols>div{flex:1 1 260px}
li{margin-bottom:8px}.on{border-color:var(--primary-color);border-width:2px}
</style>`;

class RecipeBoxCard extends HTMLElement {
  setConfig() { if (!this.shadowRoot) this.attachShadow({ mode: "open" }); }
  set hass(hass) { this._hass = hass; if (!this._loaded) this.load(); }
  getCardSize() { return 8; }
  async load() {
    this._loaded = true;
    try {
      this.recipes = await this._hass.callWS({ type: "recipe_box/list" });
      this.showList();
    } catch (e) { this.paint(`Could not load recipes: ${esc(e.message)}`); }
  }
  paint(html) { this.shadowRoot.innerHTML = `${CSS}<ha-card>${html}</ha-card>`; }
  showList() {
    this.lock?.release(); this.lock = null;
    this.paint(`<input placeholder="Search name, tag or ingredient"><div id="l"></div><button class="row" id="r">Refresh</button>`);
    const input = this.shadowRoot.querySelector("input");
    const list = this.shadowRoot.querySelector("#l");
    const draw = () => {
      const q = input.value.toLowerCase();
      list.innerHTML = "";
      this.recipes
        .filter((r) => JSON.stringify([r.title, r.tags, r.variants]).toLowerCase().includes(q))
        .forEach((r) => {
          const b = document.createElement("button");
          b.className = "row"; b.textContent = r.title;
          b.onclick = () => this.showRecipe(r, 0);
          list.append(b);
        });
    };
    input.oninput = draw; draw();
    this.shadowRoot.querySelector("#r").onclick = () => this.load();
  }
  async showRecipe(r, i) {
    const v = r.variants[i] || { ingredients: [] };
    const items = (a) => a.map((x) => `<li>${esc(x)}</li>`).join("");
    this.paint(`<button id="back">← Recipes</button><h2>${esc(r.title)}</h2>
      ${r.variants.length > 1 ? r.variants.map((x, n) => `<button data-n="${n}" class="${n === i ? "on" : ""}">${esc(x.yield)}</button> `).join("") : ""}
      <p>${esc([v.yield && "Yield: " + v.yield, v.time].filter(Boolean).join(" · "))}</p>
      <div class="cols"><div><h3>Ingredients</h3><ul>${items(v.ingredients)}</ul></div>
      <div><h3>Directions</h3><ol>${items(r.steps)}</ol>${r.notes.map((n) => `<p>${esc(n)}</p>`).join("")}</div></div>`);
    this.shadowRoot.querySelector("#back").onclick = () => this.showList();
    this.shadowRoot.querySelectorAll("[data-n]").forEach((b) => (b.onclick = () => this.showRecipe(r, +b.dataset.n)));
    try { if (!this.lock || this.lock.released) this.lock = await navigator.wakeLock?.request("screen"); } catch (e) {}
  }
}
customElements.define("recipe-box-card", RecipeBoxCard);
window.customCards = window.customCards || [];
window.customCards.push({ type: "recipe-box-card", name: "Recipe Box", description: "Browse your recipes" });
