// ===== 韓国食品さがし（ファインダー） =====
// 商品を足すときは PRODUCTS に1行追加します。
// cat: ramen / snack / sauce / side / drink
// spice: 0=辛くない 1=ピリ辛 2=辛い 3=激辛
// scenes: first(はじめて) home(おうちごはん) snack(おつまみ・おやつ) gift(ギフト) stock(まとめ買い)
// q: 楽天で検索することば

const RAKUTEN_AFF = "5acf897c.7e44bef9.5acf897d.cf67f1ea";

const PRODUCTS = [
  // ラーメン
  { name: "辛ラーメン", cat: "ramen", spice: 2, scenes: ["first", "home", "stock"], icon: "ramen", desc: "韓国ラーメンの定番。うまみのあるピリ辛スープ。", q: "辛ラーメン 袋麺", link: "shin-vs-buldak.html" },
  { name: "ブルダック炒め麺", cat: "ramen", spice: 3, scenes: ["home", "stock"], icon: "fire", desc: "甘辛ソースの汁なし激辛麺。辛いもの好きに。", q: "ブルダック炒め麺", link: "shin-vs-buldak.html" },
  { name: "カルボブルダック炒め麺", cat: "ramen", spice: 2, scenes: ["first", "home"], icon: "cheese", desc: "クリーミーなカルボ味。定番ブルダックよりマイルド。", q: "カルボブルダック" },
  { name: "チャパゲティ", cat: "ramen", spice: 0, scenes: ["first", "home"], icon: "bowl", desc: "韓国風ジャージャー麺。辛くないので子どもとも。", q: "チャパゲティ" },
  { name: "ノグリ", cat: "ramen", spice: 1, scenes: ["home", "stock"], icon: "ramen", desc: "太めのもちもち麺と海鮮風味のピリ辛スープ。", q: "ノグリ ラーメン" },
  { name: "ジンラーメン（マイルド）", cat: "ramen", spice: 1, scenes: ["first", "home", "stock"], icon: "bowl", desc: "辛さひかえめで食べやすい、人気の袋麺。", q: "ジンラーメン マイルド" },

  // お菓子
  { name: "チョコパイ（オリオン）", cat: "snack", spice: 0, scenes: ["first", "snack", "gift"], icon: "candy", desc: "韓国の国民的おやつ。配りやすい個包装。", q: "オリオン チョコパイ" },
  { name: "ハニーバターアーモンド", cat: "snack", spice: 0, scenes: ["snack", "gift"], icon: "candy", desc: "甘じょっぱい味つきアーモンド。フレーバーが豊富。", q: "ハニーバターアーモンド" },
  { name: "コブクチップ", cat: "snack", spice: 0, scenes: ["snack"], icon: "candy", desc: "サクサクの層になったコーンスナック。", q: "コブクチップ" },
  { name: "セウカン（えびせん）", cat: "snack", spice: 0, scenes: ["first", "snack"], icon: "ramen", desc: "韓国の定番えびせん。おつまみにも。", q: "セウカン" },
  { name: "ペペロ", cat: "snack", spice: 0, scenes: ["snack", "gift"], icon: "spoon", desc: "チョコがけスティック菓子。プチギフトに。", q: "ペペロ" },

  // 調味料
  { name: "コチュジャン", cat: "sauce", spice: 2, scenes: ["first", "home"], icon: "chili", desc: "甘辛い韓国みそ。ビビンバや炒め物に。", q: "コチュジャン" },
  { name: "サムジャン", cat: "sauce", spice: 1, scenes: ["home"], icon: "cabbage", desc: "焼き肉を葉っぱで包むときのみそ。", q: "サムジャン" },
  { name: "ダシダ（牛肉だし）", cat: "sauce", spice: 0, scenes: ["home", "stock"], icon: "spoon", desc: "スープやチゲの味つけに使う韓国のだしの素。", q: "ダシダ" },
  { name: "トッポッキソース", cat: "sauce", spice: 2, scenes: ["first", "home"], icon: "chili", desc: "おもちとからめるだけで屋台風トッポッキに。", q: "トッポッキソース" },
  { name: "プルコギのたれ", cat: "sauce", spice: 0, scenes: ["first", "home"], icon: "bowl", desc: "お肉を漬けて焼くだけ。甘めで辛くない。", q: "プルコギのたれ" },

  // ごはんのお供・惣菜
  { name: "韓国のり", cat: "side", spice: 0, scenes: ["first", "home", "stock", "gift"], icon: "onigiri", desc: "ごま油と塩の香ばしい味つけのり。", q: "韓国のり" },
  { name: "宗家（チョンガ）キムチ", cat: "side", spice: 2, scenes: ["first", "home"], icon: "cabbage", desc: "韓国の人気キムチブランド。選び方は記事で解説。", q: "宗家 キムチ", link: "kimchi-guide.html" },
  { name: "チーズトッポッキセット", cat: "side", spice: 1, scenes: ["first", "home"], icon: "cheese", desc: "もち・ソース・チーズがセット。材料いらず。", q: "チーズトッポッキ セット" },
  { name: "チャンジャ", cat: "side", spice: 2, scenes: ["snack", "home"], icon: "bottle", desc: "たらの内臓の塩辛。お酒のおつまみに。", q: "チャンジャ" },
  { name: "チュクミポックム（イイダコ炒め）", cat: "side", spice: 3, scenes: ["home", "gift"], icon: "soup", desc: "イイダコのコチュジャン炒め。冷凍のお取り寄せ。", q: "チュクミ ポックム" },

  // ドリンク
  { name: "バナナ牛乳", cat: "drink", spice: 0, scenes: ["first", "snack"], icon: "milk", desc: "韓国の定番ドリンク。やさしい甘さ。", q: "バナナ牛乳 韓国" },
  { name: "ミルキス", cat: "drink", spice: 0, scenes: ["first", "snack", "stock"], icon: "cup", desc: "ミルク風味のやさしい炭酸飲料。", q: "ミルキス" },
  { name: "トウモロコシのひげ茶", cat: "drink", spice: 0, scenes: ["home", "stock"], icon: "candy", desc: "香ばしい韓国のお茶。ごはんにも合う。", q: "トウモロコシのひげ茶" },
  { name: "ゆず茶", cat: "drink", spice: 0, scenes: ["first", "gift"], icon: "cup", desc: "お湯で割るだけ。びん入りでギフトにも。", q: "ゆず茶 韓国" },
];

const SPICE_LABEL = ["辛くない", "ピリ辛", "辛い", "激辛"];

function rakutenLink(q) {
  const url = "https://search.rakuten.co.jp/search/mall/" + encodeURIComponent(q) + "/";
  const enc = encodeURIComponent(url);
  return `https://hb.afl.rakuten.co.jp/ichiba/${RAKUTEN_AFF}/?pc=${enc}&link_type=text`;
}


// 商品カード1枚分のHTML（トップのさがす・カテゴリーページで共通）
function productCard(p) {
  return `
      <article class="f-card">
        <div class="f-icon"><img src="images/icons/${p.icon}.svg" alt=""></div>
        <div class="f-body">
          <h3>${p.name}</h3>
          <span class="f-spice s${p.spice}">${p.spice ? '<img src="images/icons/chili.svg" alt="">'.repeat(p.spice) : '<img src="images/icons/milk.svg" alt="">'} ${SPICE_LABEL[p.spice]}</span>
          <p>${p.desc}</p>
          <div class="f-btns">
            ${p.link ? `<a href="${p.link}" class="btn-line">記事を読む</a>` : ""}
            <a href="${rakutenLink(p.q)}" class="btn-fill" rel="nofollow sponsored noopener" target="_blank">楽天で見る</a>
          </div>
        </div>
      </article>`;
}

(function () {
  const root = document.getElementById("finder");
  if (!root) return;
  const state = { cat: "all", spice: "all", scene: "all", all: false };
  const LIMIT = 10;
  const list = root.querySelector(".finder-results");
  const count = root.querySelector(".finder-count");

  function render() {
    const hits = PRODUCTS.filter(p =>
      (state.cat === "all" || p.cat === state.cat) &&
      (state.spice === "all" || p.spice === Number(state.spice)) &&
      (state.scene === "all" || p.scenes.includes(state.scene))
    );
    count.textContent = hits.length ? `${hits.length}件みつかりました♪` : "ぴったりの商品がありませんでした…条件をひとつ外してみてね";
    const shown = state.all ? hits : hits.slice(0, LIMIT);
    list.innerHTML = shown.map(productCard).join("") +
      (hits.length > shown.length ? `<button class="f-more">もっと見る（あと${hits.length - shown.length}件）</button>` : "");
    const more = list.querySelector(".f-more");
    if (more) more.onclick = () => { state.all = true; render(); };
  }

  root.querySelectorAll(".chips").forEach(group => {
    group.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      group.querySelectorAll("button").forEach(x => x.classList.remove("on"));
      b.classList.add("on");
      state[group.dataset.key] = b.dataset.v;
      state.all = false;
      render();
    });
  });
  render();
})();

// カテゴリーページ：<div class="finder-results cat-products" data-cats="ramen,side"> に商品を並べる
document.querySelectorAll(".cat-products").forEach(box => {
  const cats = box.dataset.cats.split(",");
  const hits = PRODUCTS.filter(p => cats.includes("all") || cats.includes(p.cat));
  box.innerHTML = hits.map(productCard).join("");
});
