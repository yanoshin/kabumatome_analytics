#!/usr/bin/env python3
"""output_1220.html にレポートカード機能を追加して output_1221.html を作る。

使い方: python3 build_card.py output_1220.html output_1221.html
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding="utf-8").read()

# 1. 既存スクリプトを除去
html, n = re.subn(r"<script>\s*\(function \(\) \{.*?</script>\s*$", "", html, flags=re.S)
assert n == 1, "既存スクリプトが見つからない"

# 2. 検索ボックスにボタンを追加し、直後にカード置き場を置く
old_count = '<span id="kbm-count" style="margin-left:.5em;color:#666;"></span>\n</div>'
assert html.count(old_count) == 1
new_count = (
    '<button id="kbm-open" type="button" class="kbm-btn">📇 レポートカードを見る</button>\n'
    '<span id="kbm-count" style="margin-left:.5em;color:#666;"></span>\n'
    '<div style="margin-top:.4em;font-size:.85em;color:#666;">'
    'IDを入れて該当者がひとりに絞られると、あなたの2026年の成績・称号・相棒をまとめたレポートカードが表示されます。Xでシェアもできます。</div>\n'
    '<div id="kbm-note" style="display:none;margin-top:.4em;font-size:.9em;color:#b26a00;">'
    '💡 該当者がひとりに絞られるとレポートカードが表示されます（IDを最後まで入力して「レポートカードを見る」を押しても表示できます）</div>\n'
    '</div>\n<div id="kbm-card-wrap"></div>'
)
html = html.replace(old_count, new_count)

STYLE = r"""
<style>
.kbm-btn{font-size:.95em;padding:.3em .8em;margin:.2em .2em .2em .5em;border:1px solid #1d9bf0;background:#1d9bf0;color:#fff;border-radius:999px;cursor:pointer}
.kbm-btn.kbm-sub{background:#fff;color:#1d9bf0}
#kbm-card{max-width:560px;margin:1em 0 1.5em;padding:1.2em 1.3em;border-radius:14px;color:#222;background:linear-gradient(135deg,#fff8e1 0%,#ffffff 55%,#e3f2fd 100%);border:2px solid #f0c14b;box-shadow:0 3px 12px rgba(0,0,0,.12);line-height:1.6}
#kbm-card .kbm-h{font-size:.85em;color:#666;margin:0}
#kbm-card .kbm-name{font-size:1.5em;font-weight:bold;margin:.1em 0 .3em}
#kbm-card .kbm-name a{color:#222;text-decoration:none}
#kbm-card .kbm-stats{display:flex;flex-wrap:wrap;gap:.6em;margin:.5em 0}
#kbm-card .kbm-stat{flex:1 1 120px;background:rgba(255,255,255,.85);border:1px solid #e5e5e5;border-radius:10px;padding:.4em .7em;text-align:center}
#kbm-card .kbm-stat b{display:block;font-size:1.6em;line-height:1.2;color:#c62828}
#kbm-card .kbm-stat span{font-size:.8em;color:#666}
#kbm-card .kbm-badges{margin:.6em 0}
#kbm-card .kbm-badge{display:inline-block;margin:.15em .3em .15em 0;padding:.1em .7em;border-radius:999px;background:#263238;color:#fff;font-size:.85em}
#kbm-card .kbm-badge.kbm-gold{background:#b8860b}
#kbm-card .kbm-sec{margin:.7em 0 .2em;font-weight:bold;font-size:.95em;border-left:4px solid #f0c14b;padding-left:.5em}
#kbm-card ul{margin:.2em 0 .2em 1.2em;padding:0}
#kbm-card .kbm-actions{margin-top:.9em}
#kbm-card .kbm-actions .kbm-btn{margin-left:0}
#kbm-card .kbm-close{float:right;border:none;background:none;font-size:1.3em;cursor:pointer;color:#888;line-height:1}
#kbm-card .kbm-msg{font-size:.85em;color:#2e7d32;margin-left:.5em}
</style>
"""

SCRIPT = r"""
<script>
//<![CDATA[
(function () {
  var YEAR = 2026;
  var TAG = 'かぶ全力ランキング2026';
  var q = document.getElementById('kbm-q');
  var count = document.getElementById('kbm-count');
  var note = document.getElementById('kbm-note');
  var wrap = document.getElementById('kbm-card-wrap');
  var nodes = document.querySelectorAll('.kbm-entry');
  var people = [], byId = {}, articles = {}, rankTies = {};

  // ---- データ読み取り（ページ内のランキングから） ----
  for (var i = 0; i < nodes.length; i++) {
    var el = nodes[i];
    var p = el.querySelector('p');
    var txt = p ? p.textContent : '';
    var rm = txt.match(/第\s*(\d+)\s*位/), cm = txt.match(/\(\s*(\d+)回/);
    var a0 = p ? p.querySelector('a') : null;
    var person = {
      key: el.getAttribute('data-id'),
      name: a0 ? a0.textContent.replace(/^@/, '') : el.getAttribute('data-id'),
      rank: rm ? +rm[1] : 0,
      count: cm ? +cm[1] : 0,
      arts: [],
      el: el
    };
    var links = el.querySelectorAll('a[href*="/archives/"]');
    for (var j = 0; j < links.length; j++) {
      var m = links[j].getAttribute('href').match(/archives\/(\d+)/);
      if (!m) continue;
      person.arts.push(m[1]);
      (articles[m[1]] = articles[m[1]] || []).push(i);
    }
    rankTies[person.rank] = (rankTies[person.rank] || 0) + 1;
    people.push(person);
    byId[person.key] = person;
  }
  var TOTAL = people.length;
  var ARTICLE_TOTAL = Object.keys(articles).length;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function artUrl(id) { return 'https://kabumatome.doorblog.jp/archives/' + id + '.html'; }
  function fmt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  // 同率を含めた下限で計算するので「上位◯%」を盛らない
  function topPercent(pr) {
    var worst = pr.rank + rankTies[pr.rank] - 1;
    var v = Math.ceil(worst / TOTAL * 1000) / 10;
    return v < 0.1 ? 0.1 : v;
  }

  // ---- 相棒（同じ記事に一緒に登場した回数） ----
  function buddies(pr) {
    var c = {};
    var self = people.indexOf(pr);
    for (var i = 0; i < pr.arts.length; i++) {
      var list = articles[pr.arts[i]];
      for (var j = 0; j < list.length; j++) {
        if (list[j] !== self) c[list[j]] = (c[list[j]] || 0) + 1;
      }
    }
    return Object.keys(c).map(function (k) { return { p: people[k], n: c[k] }; })
      .sort(function (a, b) { return b.n - a.n || a.p.rank - b.p.rank; });
  }

  // ---- 称号 ----
  function badges(pr, bud) {
    var r = [], gold = [];
    if (pr.rank === 1) gold.push('👑 ' + YEAR + '年 年間王者');
    else if (pr.rank <= 3) gold.push('🥇 表彰台');
    else if (pr.rank <= 10) gold.push('🏆 トップ10');
    else if (pr.rank <= 50) gold.push('🎖 トップ50');
    if (pr.count >= 50) r.push('🏛 殿堂入り');
    else if (pr.count >= 20) r.push('⭐ 大常連');
    else if (pr.count >= 10) r.push('📌 常連');
    else if (pr.count >= 5) r.push('🌱 準常連');
    else if (pr.count >= 2) r.push('🔁 リピーター');
    else r.push('✨ 掲載おめでとう');
    var solo = pr.arts.filter(function (a) { return articles[a].length === 1; }).length;
    if (solo >= 3) r.push('🎤 単独採用の名手（' + solo + '回）');
    else if (solo >= 1) r.push('🎤 単独採用あり');
    if (bud.length && bud[0].n >= 3) r.push('🤝 名コンビあり');
    var big = pr.arts.filter(function (a) { return articles[a].length >= 20; }).length;
    if (big >= 1) r.push('🎪 大型記事出演');
    return { gold: gold, normal: r };
  }

  function render(pr, noScroll) {
    var bud = buddies(pr);
    var bg = badges(pr, bud);
    var arts = pr.arts.slice().sort(function (a, b) { return +a - +b; });
    var star = pr.arts.slice().sort(function (a, b) {
      return articles[b].length - articles[a].length || +a - +b;
    })[0];
    var ties = rankTies[pr.rank];
    var pct = topPercent(pr);
    var h = '';
    h += '<div id="kbm-card"><button type="button" class="kbm-close" title="閉じる">×</button>';
    h += '<p class="kbm-h">市況かぶ全力2階建 登場ランキング' + YEAR + ' レポートカード</p>';
    h += '<div class="kbm-name"><a href="https://twitter.com/' + esc(pr.name) + '" target="_twitter" rel="nofollow">@' + esc(pr.name) + '</a> さん</div>';
    h += '<div class="kbm-stats">';
    h += '<div class="kbm-stat"><b>第' + pr.rank + '位</b><span>' + fmt(TOTAL) + '名中' + (ties > 1 ? '（同率' + fmt(ties) + '名）' : '') + '</span></div>';
    h += '<div class="kbm-stat"><b>' + pr.count + '回</b><span>登場記事数（全' + ARTICLE_TOTAL + '記事中）</span></div>';
    if (pct <= 50) {
      h += '<div class="kbm-stat"><b>上位' + pct + '%</b><span>登場者全体の中で</span></div>';
    } else {
      h += '<div class="kbm-stat"><b>' + bud.length + '名</b><span>一緒に登場した人</span></div>';
    }
    h += '</div><div class="kbm-badges">';
    bg.gold.forEach(function (t) { h += '<span class="kbm-badge kbm-gold">' + esc(t) + '</span>'; });
    bg.normal.forEach(function (t) { h += '<span class="kbm-badge">' + esc(t) + '</span>'; });
    h += '</div>';

    h += '<div class="kbm-sec">🤝 相棒（同じ記事によく一緒に登場した人）</div>';
    if (bud.length) {
      h += '<ul>';
      bud.slice(0, 3).forEach(function (b) {
        h += '<li><a href="#" data-kbm="' + esc(b.p.key) + '">@' + esc(b.p.name) + '</a> さん（' + b.n + '回共演・第' + b.p.rank + '位）</li>';
      });
      h += '</ul>';
    } else {
      h += '<div style="font-size:.9em;color:#666;">共演者なし（すべて単独採用！）</div>';
    }

    h += '<div class="kbm-sec">🎬 名場面</div><ul>';
    if (arts.length === 1) {
      h += '<li><a href="' + artUrl(star) + '" target="_twitter" rel="nofollow">' + YEAR + '年の登場記事</a>（' + articles[star].length + '名が登場）</li></ul>';
    } else {
    h += '<li><a href="' + artUrl(star) + '" target="_twitter" rel="nofollow">最多共演の記事</a>（' + articles[star].length + '名が登場）</li>';
    h += '<li><a href="' + artUrl(arts[0]) + '" target="_twitter" rel="nofollow">' + YEAR + '年の初登場記事</a>';
    if (arts.length > 1) h += ' ／ <a href="' + artUrl(arts[arts.length - 1]) + '" target="_twitter" rel="nofollow">最新の登場記事</a>';
    h += '</li></ul>';
    }

    h += '<div class="kbm-actions">';
    h += '<button type="button" class="kbm-btn" data-act="share">𝕏 でシェア</button>';
    h += '<button type="button" class="kbm-btn kbm-sub" data-act="copy">🔗 このカードのURLをコピー</button>';
    h += '<span class="kbm-msg"></span></div></div>';
    wrap.innerHTML = h;
    wrap.setAttribute('data-cur', pr.key);
    if (!noScroll) wrap.scrollIntoView({ behavior: 'smooth', block: 'start' });
    if (window.history && history.replaceState) {
      history.replaceState(null, '', cardUrl(pr));
    }
  }

  function cardUrl(pr) {
    return location.origin + location.pathname + '?id=' + encodeURIComponent(pr.name);
  }
  // X の文字数カウント（日本語などは2、URLは一律23）でおおよそ判定する
  function xWeight(s) {
    var w = 0;
    for (var i = 0; i < s.length; i++) w += s.charCodeAt(i) < 0x1100 ? 1 : 2;
    return w;
  }
  function shareText(pr) {
    var bud = buddies(pr);
    var bg = badges(pr, bud);
    var title = (bg.gold[0] || bg.normal[0]).replace(/^\S+\s/, '');
    var base = '市況かぶ全力2階建 登場ランキング' + YEAR + 'で @' + pr.name + ' は第' + pr.rank + '位（' +
      pr.count + '回登場' + (topPercent(pr) <= 50 ? '・上位' + topPercent(pr) + '%' : '') + '）でした！ 称号：' + title;
    // 相棒（カードに出している上位3名）をメンション。280字を超えるなら下位から外す
    var mentions = bud.slice(0, 3).map(function (b) { return '@' + b.p.name; });
    var extra = 1 + 23 + 2 + xWeight(TAG); // 改行・URL・ハッシュタグ分
    while (mentions.length) {
      var t = base + '\n相棒：' + mentions.join(' ');
      if (xWeight(t) + extra <= 280) return t;
      mentions.pop();
    }
    return base;
  }

  function find(v) {
    v = String(v || '').trim().replace(/^@/, '').toLowerCase();
    if (!v) return null;
    if (byId[v]) return byId[v];
    var hits = people.filter(function (pr) { return pr.key.indexOf(v) !== -1; });
    return hits.length === 1 ? hits[0] : null;
  }

  // ---- 検索（既存機能） ----
  function apply() {
    var v = q.value.trim().replace(/^@/, '').toLowerCase();
    var n = 0, last = null;
    for (var i = 0; i < people.length; i++) {
      var hit = v === '' || people[i].key.indexOf(v) !== -1;
      people[i].el.style.display = hit ? '' : 'none';
      if (hit) { n++; last = people[i]; }
    }
    count.textContent = v === '' ? '' : n + ' 件ヒット';
    note.style.display = v !== '' && n > 1 ? '' : 'none';
    if (v !== '' && n === 1) {
      if (wrap.getAttribute('data-cur') !== last.key) render(last, true);
    } else {
      closeCard();
    }
  }
  function closeCard() {
    if (!wrap.getAttribute('data-cur')) return;
    wrap.innerHTML = ''; wrap.removeAttribute('data-cur');
    if (history.replaceState) history.replaceState(null, '', location.origin + location.pathname);
  }
  q.addEventListener('input', apply);
  q.addEventListener('keydown', function (e) { if (e.key === 'Enter') openFromInput(); });

  function openFromInput() {
    var pr = find(q.value);
    if (pr) { render(pr); return; }
    count.textContent = q.value.trim() === '' ? 'IDを入力してください'
      : '該当IDが1件に絞れません（完全一致か、1件ヒットになるまで入力してください）';
  }
  document.getElementById('kbm-open').addEventListener('click', openFromInput);

  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('[data-kbm],[data-act],.kbm-close') : null;
    if (!t) return;
    if (t.classList.contains('kbm-close')) {
      closeCard();
      return;
    }
    var key = t.getAttribute('data-kbm');
    if (key) { e.preventDefault(); if (byId[key]) render(byId[key]); return; }
    var pr = byId[wrap.getAttribute('data-cur')];
    if (!pr) return;
    var msg = wrap.querySelector('.kbm-msg');
    if (t.getAttribute('data-act') === 'share') {
      var u = 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText(pr)) +
        '&url=' + encodeURIComponent(cardUrl(pr)) + '&hashtags=' + encodeURIComponent(TAG);
      window.open(u, '_blank', 'noopener');
    } else if (t.getAttribute('data-act') === 'copy') {
      var url = cardUrl(pr);
      var done = function () { msg.textContent = 'コピーしました'; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () { prompt('URLをコピーしてください', url); });
      } else { prompt('URLをコピーしてください', url); }
    }
  });

  // ---- ?id=xxx / #id=xxx で開いたら自動表示 ----
  var m = location.search.match(/[?&]id=([^&]+)/) || location.hash.match(/id=([^&]+)/);
  if (m) {
    var pr = find(decodeURIComponent(m[1]));
    if (pr) { q.value = pr.name; apply(); render(pr); }
  }
})();
//]]>
</script>
"""

html = html.rstrip() + "\n" + STYLE + SCRIPT
open(dst, "w", encoding="utf-8").write(html)
print("wrote", dst, len(html))
