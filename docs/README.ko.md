<p align="center">
  <img src="images/project-mark.svg" alt="세 개의 주탑을 잇는 포스교" width="120">
</p>

<h1 align="center">North British Express</h1>

<p align="center">
  <strong>1890년 무렵, 스코틀랜드 포스교를 건너는 증기열차를 따라가는 4K 단편.</strong>
</p>

<p align="center">
  <a href="#라이선스"><img src="badges/license.svg" alt="License: MIT / CC BY 4.0"></a>
  <img src="badges/astra.svg" alt="Made with Astra 6.2">
  <img src="badges/python.svg" alt="Python · bpy">
  <img src="badges/blender.svg" alt="Blender 5.2 LTS">
</p>

<p align="center">
  <a href="../README.md">English</a> | <strong>한국어</strong> | <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#작품-소개">작품 소개</a> |
  <a href="#제작-자료와-에셋-크레디트">제작 자료</a> |
  <a href="#장면을-만든-과정">제작 과정</a> |
  <a href="#열-컷-살펴보기">장면 안내</a> |
  <a href="#blender-장면-열기와-렌더링">다시 렌더하기</a> |
  <a href="#영상-사양과-렌더-시간">렌더 시간</a> |
  <a href="#라이선스">라이선스</a>
</p>

---

## 작품 소개

영상은 유압 공구가 달군 리벳의 끝을 둥글게 눌러 펴는 장면으로 시작한다. 강 위에서 철골이 맞물리고 열차가 들어서면, 카메라는 구동륜을 따라 운전실 안으로 향한다. 포스교는 W. 웨스트호펜의 도면을, 기관차는 Historic Environment Scotland 소장 사진 DP 108475를 참고해 모델링했다. Astra 6.2로 Python 스크립트를 작성하고 다듬어 열 컷을 하나의 Blender 장면에 구성했다. 32초 분량의 영상은 Cycles로 렌더링했다.

![달군 리벳에서 포스교 전경까지 이어지는 32초 단편 전체.](images/film-preview.webp)

*32초 전체 무음 미리보기.* [소리와 함께 보기 · 720p](../film/north-british-express-readme.mp4)

[4K 원본](../film/north-british-express-4k.mp4) · [1080p 영상](../film/north-british-express-1080p.mp4) · [편집 가능한 Blender 장면](../scenes/north-british-express.blend) · [스테레오 음향](../film/soundtrack.wav)

## 제작 자료와 에셋 크레디트

웨스트호펜의 1890년 기술서 『The Forth Bridge』 42쪽 그림 89–94에는 화강암 교각 위에서 철골 부재가 받침과 맞물리는 구조가 그려져 있다. 61쪽 그림 155–156에서는 속이 빈 레일 단면과 이음부 아래의 이음판, 선로를 따라 길게 놓인 티크 침목을 확인할 수 있다. 기관차 모델은 기록 사진 DP 108475에 맞춰 정면에서 약간 비껴난 위치에서 촬영했다. 두 이미지를 대조하며 운전실 입구의 곡선, 큰 바퀴 위로 길게 이어지는 덮개, 굴뚝 아래 연실에서 발판 쪽으로 넓어지는 받침의 윤곽을 다듬었다. 흑백 사진에 담기지 않은 도장 색은 촬영을 위해 정했다. [교량 도면 원문](production/credits.md#drawings-used-in-the-model) · [기관차 기록 사진](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · 도판 III의 교량 전체 측면도와 평면도 ([왼쪽](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [오른쪽](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87))

| 1890년 기술서 42쪽 · 주탑 하부 도면 | 영상 645번째 프레임 · 26.83초 |
| --- | --- |
| [![웨스트호펜 기술서 42쪽. 교각 위 철골 접합부의 평면도와 단면도](images/westhofen-bedplates.png)](images/westhofen-bedplates.png) | [![영상 645프레임. 화강암 교각 위에 놓인 철골과 받침판](images/pier-bearing.jpg)](images/pier-bearing.jpg) |

- **지형.** 해안선과 숲·초지 등 지표의 분포에는 OpenStreetMap 기여자의 데이터(© OpenStreetMap contributors, ODbL)를 사용했다. 언덕의 높이는 Mapzen Terrain Tiles에서 가져왔고, 그 지형 위에 물가 마을과 방풍림을 배치했다. [OSM 크레디트](https://www.openstreetmap.org/copyright) · [고도 자료](https://registry.opendata.aws/terrain-tiles/)
- **표면과 빛.** 리벳이 박히는 철판에는 Poly Haven의 *Rusty Metal* 스캔을, 섬의 바위에는 *Rock Face 03* 스캔을 입혔다. 수면과 금속이 주변 하늘을 반사하도록 *Kloppenheim 06 (Pure Sky)* HDRI를 환경광으로 사용했다. 세 자료 모두 CC0로 공개돼 있다. [스캔·HDRI 원작자](production/credits.md#scanned-materials-and-sky)
- **승무원.** 기관사와 화부의 얼굴은 MakeHuman Community가 CC0로 공개한 인체 메시 HM08에서 머리 형상을 가져와 다듬었다. 모자와 작업복, 화부가 삽으로 화구에 석탄을 넣는 자세는 이 장면을 위해 만들었다. [HM08 원본](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **음향.** 열차가 달리는 소리에는 조제프 사르댕(Joseph Sardin)이 프랑스 마르텔의 증기열차 맨 앞 객차에서 녹음한 CC0 음원 *Steam Locomotive #2*를 썼다. 그 위에 구동륜의 회전에 맞춘 배기음, 밸브에서 증기가 빠질 때 나는 소리, 기적 소리와 화부의 삽질 소리를 얹었다. [열차 녹음 원본](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[전체 출처·도면 스캔·원작자·이용 조건](production/credits.md)

## 장면을 만든 과정

1. **도면의 치수에 맞춰 다리를 조립했다.** 주탑에서 한쪽으로 뻗는 캔틸레버의 길이는 680피트이고, 마주 보는 두 끝을 잇는 경간은 350피트다. 도면의 치수를 미터로 환산했다. 이 치수를 기준으로 화강암 교각 위에 강관과 격자 부재를 배치했다. 시공 장면에서는 부재를 공정별로 묶어 나타나는 프레임을 달리했다. 탑 양쪽으로 철골이 한 구간씩 뻗고, 마지막에 가운데 경간이 연결된다. [교량 조립 코드](../src/forth/structure.py)
2. **기관차는 차체 윤곽부터 맞췄다.** 기록 사진과 같은 방향에서 초기 모델을 보니 운전실 지붕이 너무 길고, 큰 바퀴 위 덮개 두 개가 따로 떨어져 보였다. 지붕 끝을 짧게 줄이고 둥글게 말아 올린 뒤 두 바퀴 위를 따라 이어지는 옆판을 만들었다. 보일러 재질은 위치에 따라 나눴다. 굴뚝 뒤에는 매연이 쌓이고, 띠와 밸브 받침 아래에는 물자국이 흐르며, 손이 닿아 닦이는 옆면에는 광택이 남는다. [기관차 윤곽](../src/train/archive_profile.py) · [보일러 재질](../src/train/patina.py)
3. **바퀴의 회전각으로 연결봉의 위치를 정했다.** 열차가 한 프레임에 0.48m 전진하면 반지름 0.965m인 구동륜은 약 0.497라디안만큼 회전한다. 이 각도로 두 바퀴의 크랭크핀 위치를 계산해 연결봉의 양 끝이 핀을 따라가게 했다. 굴뚝에서 뿜어져 나오는 연기와 배기음은 구동륜 한 바퀴에 네 번, 초당 약 7.6회로 맞췄다. 기적과 실린더 배수밸브에서 나오는 증기에는 각각 별도의 작동 시간을 줬다. [운동·촬영 설정](../src/photography.py) · [승무원과 증기](../src/train/life.py)
4. **가까이 보이는 부품에는 깊이를 줬다.** 객차의 유리를 나무 창틀에서 약 11cm 안쪽에 넣었다. 카메라가 비스듬히 지나가면 창턱의 그림자 너머로 칸막이와 차양이 나타난다. 운전실에서는 화구문 틈으로 새어 나오는 빛이 화부의 손과 배관을 비춘다. 교각 위에는 보강판과 고정 볼트를 갖춘 받침을 얹고, 화강암은 수면에 닿아 젖는 부분의 색과 거칠기가 함께 달라지도록 했다. [객차 단면](../src/train/coaches.py) · [선로·교각](../src/forth/ironwork.py)
5. **철골에 가리는 곳과 소리가 나는 순간을 확인했다.** 기관차를 따라가는 컷에서는 카메라와 차체의 여덟 지점 사이를 철골이 가리는지 102프레임 모두 검사했다. 구동륜 접사에서 난간이 연결봉을 가려 카메라를 난간 안쪽으로 옮겼다. 기적과 배수밸브 소리는 해당 장치에서 증기가 나오기 시작하는 프레임에 맞췄다. [102프레임 시야 검사](../scripts/check_scene.py) · [음향 제작 코드](../scripts/build_sound.py)

![왼쪽은 초기 기관차, 오른쪽은 수정본. 아래쪽 확대 이미지에서 보일러 얼룩과 연기실 받침의 곡선을 비교할 수 있다.](images/locomotive-comparison.jpg)

*기준 장면의 172번째 프레임. 카메라·조명·셔터·노출을 그대로 두고 기관차의 윤곽과 표면을 비교했다. 완성 영상에서는 열차의 속도와 카메라 경로도 다시 정했다.* [비교 렌더 코드](../scripts/compare.py)

## 열 컷 살펴보기

프레임 번호는 1부터 세며, 표의 시작·끝 프레임은 모두 해당 컷에 들어간다.

| 프레임 | 두 컷의 동작과 구도 |
| --- | --- |
| 1–56 / 57–144 | 유압 공구에 눌려 짧고 넓어지는 리벳 끝 / 주탑에서 양쪽으로 뻗고 중앙에서 연결되는 철골 |
| 145–230 / 231–332 | 선로 옆 카메라를 향해 다가오는 기관차 / 열차와 나란히 달리며 보는 연실문과 보일러 이음매 |
| 333–410 / 411–476 | 두 구동륜과 함께 움직이는 연결봉 / 운전실의 압력계와 유리 수위계, 화구 앞에서 일하는 화부 |
| 477–572 / 573–616 | 철골 사이로 드러나는 기관차와 굴뚝에서 뿜어져 나오는 연기 / 수면 가까이에서 올려다본 선로와 객차 |
| 617–666 / 667–768 | 화강암 교각 위의 받침판과 수면을 따라 남은 물때 / 포스만 너머로 교량의 세 탑이 겹쳐 보이는 전경 |

[시공 장면](images/bridge-assembly.jpg) · [구동륜 접사](images/driving-wheels.jpg) · [운전실](images/footplate.jpg) · [교각 받침](images/pier-bearing.jpg) · [포스만 전경](images/estuary.jpg)

[단계별 제작 과정과 코드 · 영어](production/workflow.md)

## Blender 장면 열기와 렌더링

저장소를 복제한 뒤 루트에서 `git lfs pull`로 영상과 Blender 파일을 내려받는다. Blender에서 [완성 장면](../scenes/north-british-express.blend)을 열고 타임라인을 원하는 컷의 첫 프레임으로 옮기면 해당 카메라의 구도를 확인할 수 있다.

소스에서 다시 만들려면 Blender 5.2, NumPy와 Pillow가 설치된 Python, FFmpeg의 `ffmpeg`와 `ffprobe`가 필요하다. 아래 명령은 저장소 루트에서 실행한다. 저장소에 지형 데이터가 들어 있어 일반 빌드에서는 지도를 다시 받을 필요가 없다. 지도 서비스에서 지형을 새로 추출할 때만 SciPy와 mapbox-vector-tile을 추가로 설치한다.

```sh
# 소스에서 교량 기준 장면과 완성 장면 생성
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py

# 제공된 완성 장면을 렌더링할 때는 여기서 시작
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

열차 속도를 바꾸려면 한 프레임에 전진하는 거리와 구동륜 반지름을 기준으로 바퀴의 회전각과 배기 박자를 함께 조정한다. 촬영 각도만 바꿀 때는 같은 교량과 열차를 그대로 쓸 수 있다. [프로젝트 소스](../src/) · [제작 스크립트](../scripts/)

## 영상 사양과 렌더 시간

4K 마스터는 **3840×2160, 24fps, 768프레임**이며 음향은 **48kHz 스테레오**다. Blender MCP로 AWS의 GPU에 렌더 작업을 나눠 보냈다. 완성본에는 오프닝 144프레임을 담은 7개 구간과, 기관차 형상을 다듬은 뒤 다시 렌더링한 29개 구간을 사용했다. 뒤쪽 624프레임은 작업 제출부터 마지막 결과 저장까지 **27분 5초**가 걸렸다. 오프닝 작업을 처음 제출한 시점부터 두 번째 작업의 마지막 결과가 저장되기까지는 중간 수정과 대기를 포함해 **47분 52초**였다. 색보정·제목·음향 합성과 4K 인코딩에는 별도로 **3분 3초**가 걸렸다. 4K 마스터와 이를 축소한 1080p 배포본을 끝까지 디코딩해 프레임별 재생 시각과 음향 길이를 확인했다. 두 파일 모두 빈 화면이나 중복 프레임은 발견되지 않았다. [렌더·검수 실측 기록](production/performance.json)

## 라이선스

이 프로젝트에서 작성한 `scripts/`와 `src/`의 Python 코드는 **MIT 라이선스**로 배포한다. 상업적 사용과 수정·재배포가 가능하다. 코드 전체나 상당 부분을 배포할 때는 저작권과 이용 허락 문구를 함께 표시하면 된다. [MIT 라이선스 원문](../LICENSE)

이 프로젝트의 영상·렌더 이미지·문서·음향 믹스와 직접 모델링한 Blender 장면 요소에는 **크리에이티브 커먼즈 저작자표시 4.0 국제(CC BY 4.0)**를 적용한다. 상업적으로 이용하거나 다른 작품에 맞게 수정·재배포할 수 있다. 사용할 때는 제작자를 ‘North British Express contributors’로 표시하고 라이선스 링크를 덧붙인다. 수정했다면 변경 사실도 밝힌다. [CC BY 4.0 원문](../LICENSES/CC-BY-4.0.txt)

Blender 파일에 내장된 에셋을 비롯한 외부 자료에는 각 원작자의 이용 조건이 적용된다. 해당 자료를 배포할 때는 원래의 출처 표기도 함께 제공한다. OpenStreetMap에서 가져온 해안선과 토지 피복 데이터는 ODbL 1.0을 따른다. [외부 자료별 출처와 이용 조건](production/credits.md)
