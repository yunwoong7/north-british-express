<p align="center">
  <img src="images/project-mark.svg" alt="フォース橋の三つの主塔" width="120">
</p>

<h1 align="center">North British Express</h1>

<p align="center">
  <strong>1890年頃のスコットランド。フォース橋を渡る蒸気機関車を追った4K短編。</strong>
</p>

<p align="center">
  <a href="#ライセンス"><img src="badges/license.svg" alt="License: MIT / CC BY 4.0"></a>
  <img src="badges/astra.svg" alt="Made with Astra 6.2">
  <img src="badges/python.svg" alt="Python · bpy">
  <img src="badges/blender.svg" alt="Blender 5.2 LTS">
</p>

<p align="center">
  <a href="../README.md">English</a> | <a href="README.ko.md">한국어</a> | <strong>日本語</strong>
</p>

<p align="center">
  <a href="#作品紹介">作品紹介</a> |
  <a href="#制作資料とアセットのクレジット">資料と出典</a> |
  <a href="#細部をどう作ったか">制作工程</a> |
  <a href="#10カットの見どころ">カット案内</a> |
  <a href="#シーンを開いてレンダリングする">再レンダリング</a> |
  <a href="#映像仕様とレンダリング時間">レンダー時間</a> |
  <a href="#ライセンス">ライセンス</a>
</p>

---

## 作品紹介

焼けたリベットの先端を油圧工具で丸く成形する接写から始まる。海上で鋼のトラスがつながり、そこへ列車がやってくる。カメラは動輪に寄り、運転室の中へ進む。橋の形状はW・ウェストホーフェンの図面、機関車の輪郭はHistoric Environment Scotland所蔵の写真DP 108475を参考にした。Astra 6.2を使ってPythonスクリプトを作成し、一つのBlenderシーンに橋と列車を組み上げた。32秒の映像はCyclesでレンダリングした。

![赤熱したリベットの接写、橋を渡る蒸気機関車、フォース湾の全景を収めた32秒のプレビュー。](images/film-preview.webp)

*プレビューは全編32秒・音声なし。* [音声付きで再生（720p）](../film/north-british-express-readme.mp4)

[4K版を見る](../film/north-british-express-4k.mp4) · [1080p版を見る](../film/north-british-express-1080p.mp4) · [編集用Blenderシーン](../scenes/north-british-express.blend) · [ステレオ音源を聴く](../film/soundtrack.wav)

## 制作資料とアセットのクレジット

橋の設計を読み解く手がかりにしたのは、W・ウェストホーフェンの技術書『The Forth Bridge』（1890年）。図版IIIで橋全体の側面図と平面図を確認し、42ページの図89〜94からは花崗岩の橋脚に鋼材を据える支承の構造を、61ページの図155〜156からは中空レールの断面、継目板、チーク材の縦まくらぎの納まりを読み取った。機関車はHistoric Environment Scotland所蔵の写真（DP 108475）とほぼ同じ斜め前方から見比べ、運転室の乗降口の曲線、動輪の上に続く覆い、煙室の下で裾を広げる受け板を作り直した。写真がモノクロのため、塗色は映像用に設定した。 [橋の図面](production/credits.md#drawings-used-in-the-model) · [機関車の記録写真](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · 図版IIIの[左半分](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86)・[右半分](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87)

| 技術書42ページの図面（1890年） | 完成映像の645フレーム目（26.83秒） |
| --- | --- |
| [![技術書42ページ。橋脚上の鋼材接合部を示す平面図と断面図](images/westhofen-bedplates.png)](images/westhofen-bedplates.png) | [![映像の645フレーム目。花崗岩の橋脚上の支承と鋼材](images/pier-bearing.jpg)](images/pier-bearing.jpg) |

- **地形**　海岸線と土地被覆にはOpenStreetMapのデータ（© OpenStreetMap contributors、ODbL）、丘陵の標高にはMapzen Terrain Tilesを使用した。水辺の集落と防風林は、現代の地形を土台に当時の風景を想定して配置した。 [OSMのクレジット](https://www.openstreetmap.org/copyright) · [標高データ](https://registry.opendata.aws/terrain-tiles/)
- **質感と照明**　接写する鋼板の表面にはPoly Havenの *Rusty Metal*、島の岩肌には *Rock Face 03* を使用した。空と環境光には *Kloppenheim 06 (Pure Sky)* のHDRIを使い、同じ空が水面と金属に映り込むようにした。3点ともCC0。 [スキャン・HDRIの制作者](production/credits.md#scanned-materials-and-sky)
- **乗務員**　機関士と機関助士の顔は、MakeHuman CommunityがCC0で公開した人体メッシュHM08の頭部を加工して作った。帽子と作業着を作り、機関士が加減弁のハンドルを握る動作と、機関助士がシャベルで火室に石炭をくべる動作を付けた。 [HM08の原形](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **音響**　走行音のベースは、ジョゼフ・サルダン（Joseph Sardin）がフランスのマルテルで走行中の蒸気列車の先頭客車から録音した *Steam Locomotive #2*（CC0）。そこに、汽笛を鳴らす音、石炭をくべる音、煙突からの排気音を、それぞれの動作に合わせて重ねた。 [元のフィールド録音を聴く](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[資料の出典・図版のスキャン・アセットの利用条件](production/credits.md)

## 細部をどう作ったか

1. **図面の寸法を架設アニメーションに落とし込む。** カンチレバーの腕は片側680フィート、向かい合う腕の先端を結ぶ吊桁は350フィート。これをメートルに換算し、鋼管やトラスの部材を、花崗岩の橋脚と同じ座標系に配置した。架設のカットでは、部材のまとまりごとに表示を切り替える。主塔から左右に腕が伸び、最後の吊桁が架かると、海峡を渡る線路がひと続きになる。 [橋の生成コード](../src/forth/structure.py)
2. **機関車のシルエットを写真に合わせる。** 初期モデルを記録写真DP 108475のアングルから見ると、運転室の屋根が長く、二つの動輪覆いが別々に突き出していた。屋根を短く丸め、動輪の上をつなぐ側板と煙室下の受け板を作り直した。形を決めてから、煙突の後ろには煤、ボイラーの締め帯や弁座の下には雨だれ、人の手で拭きやすい側面には磨いた艶を加えた。 [機関車の輪郭](../src/train/archive_profile.py) · [ボイラーの材質](../src/train/patina.py)
3. **車輪・連結棒・排気のタイミングをそろえる。** 列車が1フレームで0.48 m進むと、半径0.965 mの動輪は約0.497ラジアン回転する。この回転角からクランクピンの位置を求めると、車輪が回っても連結棒の両端がピンから外れない。煙突の排気とドラフト音は動輪1回転につき4拍、毎秒約7.6拍。汽笛の蒸気とシリンダーの排水弁から吹き出す蒸気は、それぞれの弁を開いたフレームに合わせた。 [走行とカメラ](../src/photography.py) · [乗務員と蒸気](../src/train/life.py)
4. **奥行きや接触が見える位置から撮る。** 客車のガラスは木の窓枠より約11 cm奥に入れた。斜めから見ると窓枠の内側に影が落ち、客室の仕切りや日よけがガラス越しにのぞく。運転室では焚口の奥に火を置き、差し出した手と配管に光が当たるようにした。橋脚の支承には補強リブとボルトを設け、花崗岩の水際は潮位を基準に色と粗さを変えて濡れた帯を表現した。 [客車の断面](../src/train/coaches.py) · [軌道と橋脚](../src/forth/ironwork.py)
5. **画面を遮る鋼材を追い、音を動きに合わせる。** 機関車に並走する102フレームは、カメラから車体の8点を結ぶ線が鋼材と交差しないか、1フレームずつ検査した。連結棒の接写では手すりが視界を横切ったため、カメラをその内側へ移した。音もカットごとに聞こえ方を変え、車輪の接写では排気音とレールの響きを前に出し、最後にカメラが水辺へ引くと、列車の音が遠のくようにした。 [102フレームの遮蔽を検査する](../scripts/check_scene.py) · [音響制作のコード](../scripts/build_sound.py)

![左が初期モデル、右が改修後。下段の拡大図では、ボイラーに残る雨だれと煙室下の受け板の曲線を見比べられる。](images/locomotive-comparison.jpg)

*基準シーンの172フレーム目を、同じカメラ、照明、シャッター設定、露出でレンダリングした比較。公開版では列車の速度とカメラの軌道も変更した。* [この比較を再現する](../scripts/compare.py)

## 10カットの見どころ

フレーム番号は1始まりで、表の範囲には始点と終点を含む。

| フレーム | 場面 |
| --- | --- |
| 1–56 / 57–144 | 油圧工具がリベットの軸端を丸い頭に成形する接写 / 主塔から桁を張り出し、中央でつなぐ |
| 145–230 / 231–332 | 線路脇のカメラに向かってくる列車 / 煙室扉とボイラーの継ぎ目を斜め前から捉えた並走カット |
| 333–410 / 411–476 | 動輪を結ぶ連結棒の動き / 運転室の圧力計とガラス水面計、機関助士が握るシャベル |
| 477–572 / 573–616 | 橋の鋼材の間を抜ける機関車とたなびく煙 / 水上から見上げる列車と鋼のトラス |
| 617–666 / 667–768 | 花崗岩の橋脚に載る支承と水際の濡れ跡 / 三つの主塔が手前から奥へと連なるフォース湾の全景 |

[架設中の橋](images/bridge-assembly.jpg) · [動輪と連結棒の接写](images/driving-wheels.jpg) · [運転室](images/footplate.jpg) · [橋脚と支承](images/pier-bearing.jpg) · [フォース湾の全景](images/estuary.jpg)

[メイキングと工程別のコードを見る（英語）](production/workflow.md)

## シーンを開いてレンダリングする

クローンしたリポジトリのルートで `git lfs pull` を実行すると、映像とBlenderファイルを取得できる。[完成シーン](../scenes/north-british-express.blend)をBlenderで開き、タイムラインを上の表のフレームに移動すると、そのカットで使ったカメラの構図を確認できる。以下のコマンドはすべてリポジトリのルートから実行する。

必要なものはBlender 5.2、FFmpeg（`ffmpeg`と`ffprobe`）、NumPyとPillowを入れたPython環境。地形データは同梱している。地図サービスから標高と海岸線を取り直す場合は、SciPyとmapbox-vector-tileも使用する。

```sh
# ソースから橋の基準シーンを組み、撮影用の完成シーンを生成する
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py

# 同梱の完成シーンを使う場合はここから実行する
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

走行速度や動輪の半径を変える場合は、排気の間隔も合わせて調整する。構図だけを変えたいときは、同じ橋と列車に別のカメラを向けて撮影できる。[シーンのソース](../src/) · [制作スクリプト](../scripts/)

## 映像仕様とレンダリング時間

4Kマスターは **3840×2160、24 fps、全768フレーム**、音声は **48 kHzステレオ**。Blender MCPを介してAWSのGPUで区間ごとに並列レンダリングした。機関車の最終形状を反映した後半624フレームは、ジョブの投入から最後の区間の保存まで **27分5秒**。冒頭144フレームのレンダーを最初に投入してから後半が仕上がるまでの経過時間は、モデルの修正や待ち時間も含めて **47分52秒**。採用した36区間に色調整を施し、タイトルと音声を合わせて4Kマスターに書き出す工程には、別途 **3分3秒** かかった。4K版と1080p版の両方を最後までデコードし、フレームの表示時刻、空白・重複フレームの有無、音声の長さを確認した。[レンダーと検査の実測記録](production/performance.json)

## ライセンス

このプロジェクトで作成した `scripts/` と `src/` のPythonコードは **MITライセンス** で提供している。商用利用、改変、再配布ができる。コードの全部または相当部分を配布する際は、著作権表示と許諾文を添える。[MITライセンス全文](../LICENSE)

本作の映像、レンダー画像、文書、音声ミックス、およびBlenderシーンの独自制作部分には **クリエイティブ・コモンズ 表示 4.0 国際（CC BY 4.0）** が適用される。商用利用、改変、再配布ができる。利用時は「North British Express contributors」とライセンスへのリンクを表示し、改変した場合はその旨を明記する。[CC BY 4.0 全文](../LICENSES/CC-BY-4.0.txt)

Blenderファイルに同梱したものを含め、第三者の素材にはそれぞれの利用条件が適用される。再配布の際は元の出典表示も添える。OpenStreetMapに由来する海岸線と土地被覆データはODbL 1.0に従う。[素材別の出典と利用条件](production/credits.md)
