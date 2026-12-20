# North British Express

![Made with Astra 6.2](badges/astra.svg) ![Python · bpy](badges/python.svg) ![Blender 5.2 LTS](badges/blender.svg)

[English](../README.md) · [한국어](README.ko.md) · **日本語**

1890年頃のスコットランドを舞台に、蒸気機関車がフォース橋を渡る姿を描いた32秒の短編。橋はW・ウェストホーフェンの当時の図面から組み上げ、機関車の輪郭はHistoric Environment Scotland所蔵の写真DP 108475に合わせた。焼けたリベットが押しつぶされる瞬間から動輪が一回転する様子まで、全10カットが同じ3Dシーンに収まっている。Astra 6.2でBlenderのPythonスクリプトを書き、Cyclesで4Kレンダーした。

![焼けたリベットの接写からフォース橋の全景まで、32秒の全編。](images/film-preview.webp)

*全編32秒の無音プレビュー。* [音声付きで見る · 720p](../film/north-british-express-readme.mp4)

[4Kマスター](../film/north-british-express-4k.mp4) · [1080p版](../film/north-british-express-1080p.mp4) · [編集用Blenderシーン](../scenes/north-british-express.blend) · [ステレオ音源](../film/soundtrack.wav)

## 制作資料とアセットのクレジット

橋の形状はW・ウェストホーフェンの技術書『The Forth Bridge』（1890年）をもとに組み立てた。42ページの図89–94は花崗岩の橋脚上で鋼材が集まる接合部を、61ページの図155–156は動輪の下を通る中空レールの断面、継目板、チーク材の縦枕木を示している。機関車はHistoric Environment Scotlandの記録写真DP 108475と同じ斜め前方から見比べ、運転室の出入口の曲線、動輪を覆う側板、裾の広がった煙室の支えを整えた。塗色はモノクロ写真からの解釈である。 [橋の図面](production/credits.md#drawings-used-in-the-model) · [機関車の記録写真](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · 橋全体の側面図・平面図、図版III ([左](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [右](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87))

| 1890年の図面 · 42ページ | 映像の645フレーム目 · 26.83秒 |
| --- | --- |
| [![技術書42ページ。橋脚上の鋼材接合部を示す平面図と断面図](images/westhofen-bedplates.png)](images/westhofen-bedplates.png) | [![映像の645フレーム目。花崗岩の橋脚上の支承と鋼材](images/pier-bearing.jpg)](images/pier-bearing.jpg) |

- **地形。** 海岸線と土地被覆には© OpenStreetMap contributorsのデータ（ODbL）、丘陵の標高にはMapzen Terrain Tilesを使用した。現代の地形を土台に、当時の水辺の集落と防風林を再構成した。 [OSMのクレジット](https://www.openstreetmap.org/copyright) · [標高データ](https://registry.opendata.aws/terrain-tiles/)
- **表面と光。** リベットを打つ鋼板にはPoly Havenの *Rusty Metal*、島の岩肌には *Rock Face 03* を使用した。空と、水面や金属に映り込む光には *Kloppenheim 06 (Pure Sky)* のHDRIを使った。いずれもCC0で公開されている。 [スキャン・HDRIの制作者](production/credits.md#scanned-materials-and-sky)
- **乗務員。** 顔はMakeHuman CommunityのCC0人体メッシュHM08から頭部を取り出して造形した。帽子、作業着、焚口で石炭をくべる姿勢はこの場面に合わせて制作した。 [HM08の原形](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **音。** 走行音にはJoseph Sardinがフランスのマルテルで蒸気列車の先頭客車から録音したCC0音源 *Steam Locomotive #2* の一部を使った。汽笛、石炭をくべる音、排気音は、画面内のバルブ、シャベル、動輪の動きに合わせて合成した。 [走行音の原音](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[出典一覧・図面のスキャン・制作者・利用条件](production/credits.md)

## 細部をどう作ったか

1. **図面の寸法から架設手順を組む。** 1890年の技術資料から、片側680フィートのカンチレバーと、その先端を結ぶ350フィートの吊桁の寸法をメートルに換算した。鋼管、格子状の部材、花崗岩の橋脚を共通の座標で配置し、架設のカットには部材ごとに出現フレームを設定した。両側から伸びる鋼材が最後に線路と同じ高さでつながる。 [橋の生成コード](../src/forth/structure.py)
2. **機関車は側面の輪郭から合わせる。** 記録写真 DP 108475 に近い位置にカメラを置くと、モデルでは運転室の屋根が長く、二つの動輪覆いが離れて見えた。屋根を短く丸め、動輪の上を長くつなぐ側板と、裾が広がる煙室の支えを作り直した。煙突の後ろには煤を、ボイラーの帯板や弁座の下には雨だれを、拭かれる側面には艶を与えた。 [機関車の輪郭](../src/train/archive_profile.py) · [ボイラーの材質](../src/train/patina.py)
3. **かみ合う部品を同じ運動式で動かす。** 列車が1フレームに0.48 m進むと、半径0.965 mの動輪は約0.497ラジアン回転する。その角度からクランクピンと連結棒の位置を求めた。煙突からの排気と音は動輪1回転につき4拍、毎秒約7.6拍でそろえた。汽笛からの蒸気とシリンダーのドレンはそれぞれの作動時にだけ噴き出す。 [走行とカメラ](../src/photography.py) · [乗務員と蒸気](../src/train/life.py)
4. **部品の接点にカメラを寄せる。** 客車のガラスは木の窓枠から約11 cm奥に収めた。窓台に影が落ち、斜めから見ると仕切りや日よけがのぞく。運転室では焚口に奥行きを与え、その光が手や配管に映るようにした。橋脚の上には補強リブとボルトを備えた支承を置き、水際の花崗岩は潮位を基準に色と粗さを同時に変化させた。 [客車の断面](../src/train/coaches.py) · [軌道と橋脚](../src/forth/ironwork.py)
5. **画面と音を別々に確かめる。** 機関車に並走する102フレームでは、車体上の8点とカメラを結ぶ視線を毎フレーム調べ、鋼材に隠れていた区間の撮影位置を修正した。走行音にはフランスのマルテルで蒸気列車の先頭客車から録音した音を使い、汽笛、蒸気の噴出、石炭をくべる音は画面の動きに合わせて合成した。 [102フレームの視線検査](../scripts/check_scene.py) · [音響制作のコード](../scripts/build_sound.py)

![左は初期モデル、右は改修後。下段の拡大図で、ボイラーに残る水跡と煙室を支える鋼板の曲線を比較できる。](images/locomotive-comparison.jpg)

*基準シーンの172フレーム目。カメラ、照明、シャッター、露出を固定して、輪郭と質感の変化を比較した。公開映像では列車の速度とカメラの軌道も変更している。* [比較レンダー用スクリプト](../scripts/compare.py)

## 10カットの見どころ

フレーム番号は1から始まり、各区間には両端のフレームを含む。

| フレーム | 画面で確かめられること |
| --- | --- |
| 1–56 / 57–144 | 工具に押されて短く太くなるリベットの頭 / 橋脚からせり出してつながる鋼材 |
| 145–230 / 231–332 | 線路脇でわずかに向きを変えるカメラに迫る列車 / 並走するカメラから見た煙室扉とボイラーの継ぎ目 |
| 333–410 / 411–476 | 動輪をつなぐ連結棒 / 運転室の圧力計、ガラス式水面計、機関助士のシャベル |
| 477–572 / 573–616 | 鉄骨の間を抜ける機関車と排気 / 水面近くから見上げた線路と客車の大きさ |
| 617–666 / 667–768 | 花崗岩の橋脚に載る支承と水際の汚れ / 三つの主塔が奥行き方向に重なるフォース湾の全景 |

[架設中の橋](images/bridge-assembly.jpg) · [動輪の接写](images/driving-wheels.jpg) · [運転室](images/footplate.jpg) · [橋脚と支承](images/pier-bearing.jpg) · [フォース湾の全景](images/estuary.jpg)

[工程別の解説とコード（英語）](production/workflow.md)

## シーンを開く・再レンダーする

リポジトリをクローンしたら、ルートで `git lfs pull` を実行して映像とBlenderファイルを取得する。[完成シーン](../scenes/north-british-express.blend)を開き、タイムラインを表のフレームに移動すると、各カットの構図を確認できる。以下のコマンドもリポジトリのルートで実行する。

Blender 5.2、FFmpegの `ffmpeg` と `ffprobe`、NumPyとPillowを使えるPython環境を用意する。地形データは同梱しているので、通常のビルドでは地図の再取得は不要。地図サービスから標高と海岸線を取り直す場合は、SciPyとmapbox-vector-tileも必要になる。

```sh
# ソースから橋の基準シーンと完成シーンを生成
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py

# 同梱の完成シーンから再撮影する場合はここから
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

動輪の動きを変える場合は、走行速度、動輪の半径、排気の間隔を合わせて調整する。カメラの変更だけなら、橋や列車をそのまま別の角度から撮影できる。[シーンのソース](../src/) · [制作スクリプト](../scripts/)

## 出力と実測値

4Kマスターは **3840×2160、24 fps、全768フレーム**。音声は **48 kHzステレオ**。Blender MCPを使い、AWSで映像を区間ごとに並列レンダーした。機関車の輪郭を確定した後半624フレームは、ジョブ投入から最後の結果の保存まで **27分5秒**。冒頭144フレームの最初の投入から後半の完了までは、途中の修正と待機を含めて **47分52秒**。採用した36区間の色調整、タイトルと音声の合成、4Kエンコードには別に **3分3秒** かかった。4K版・1080p版とも最後までデコードし、フレームの表示時刻、空白・重複フレーム、音声の長さを検査した。[レンダーと検査の実測記録](production/performance.json)
