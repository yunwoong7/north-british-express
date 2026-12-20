# North British Express

![Made with Astra 6.2](badges/astra.svg) ![Python · bpy](badges/python.svg) ![Blender 5.2 LTS](badges/blender.svg)

[English](../README.md) · **한국어** · [日本語](README.ja.md)

스코틀랜드 포스교를 건너는 1890년 무렵의 증기열차를 담은 32초 단편이다. 교량은 W. 웨스트호펜의 당시 도면으로 조립했고, 기관차의 윤곽은 Historic Environment Scotland 소장 사진 DP 108475에 맞췄다. 달군 리벳이 눌리는 순간부터 커다란 구동륜이 한 바퀴 도는 모습까지, 열 컷은 같은 3D 공간에서 이어진다. Astra 6.2로 Blender Python 스크립트를 작성·수정하고 Cycles로 4K 렌더했다.

![달군 리벳에서 포스교 전경까지 이어지는 32초 단편 전체.](images/film-preview.webp)

*32초 전체 무음 미리보기.* [소리와 함께 보기 · 720p](../film/north-british-express-readme.mp4)

[4K 원본](../film/north-british-express-4k.mp4) · [1080p 영상](../film/north-british-express-1080p.mp4) · [편집 가능한 Blender 장면](../scenes/north-british-express.blend) · [스테레오 음향](../film/soundtrack.wav)

## 제작 자료와 에셋 크레디트

교량은 W. 웨스트호펜의 1890년 기술서 『The Forth Bridge』를 바탕으로 만들었다. 42쪽 그림 89–94에는 화강암 교각 위에서 철골이 만나는 모습이, 61쪽 그림 155–156에는 구동륜 아래를 지나는 레일의 빈 단면과 이음판, 티크 침목이 그려져 있다. 기관차는 Historic Environment Scotland의 기록 사진 DP 108475와 비슷한 각도로 대조해 운전실 입구의 곡선, 큰 바퀴를 따라 이어지는 덮개, 아래로 벌어지는 연기실 받침을 맞췄다. 도장 색은 흑백 사진을 바탕으로 해석했다. [교량 도면 원문](production/credits.md#drawings-used-in-the-model) · [기관차 기록 사진](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · 교량 전체 측면도·평면도, 도판 III ([왼쪽](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [오른쪽](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87))

| 1890년 도면 · 42쪽 | 영상 645프레임 · 26.83초 |
| --- | --- |
| [![웨스트호펜 기술서 42쪽. 교각 위 철골 접합부의 평면도와 단면도](images/westhofen-bedplates.png)](images/westhofen-bedplates.png) | [![영상 645프레임. 화강암 교각 위에 놓인 철골과 받침판](images/pier-bearing.jpg)](images/pier-bearing.jpg) |

- **지형.** 해안선과 토지 피복은 © OpenStreetMap contributors의 자료(ODbL), 언덕 높이는 Mapzen Terrain Tiles에서 가져왔다. 현대 지형 위에 당시의 물가 마을과 방풍림을 재구성했다. [OSM 크레디트](https://www.openstreetmap.org/copyright) · [고도 자료](https://registry.opendata.aws/terrain-tiles/)
- **표면과 빛.** 리벳 접사의 철판에는 Poly Haven의 *Rusty Metal*, 섬의 암반에는 *Rock Face 03*을 썼다. 하늘과 수면·금속에 비치는 반사광은 *Kloppenheim 06 (Pure Sky)* HDRI에서 왔다. 세 에셋 모두 CC0다. [스캔·HDRI 원작자](production/credits.md#scanned-materials-and-sky)
- **승무원.** 얼굴은 MakeHuman Community의 CC0 인체 메시 HM08에서 머리 부분을 가공했다. 모자와 작업복, 화구 앞에서 삽을 쓰는 자세는 장면에 맞춰 만들었다. [HM08 원본](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **음향.** 조제프 사르댕(Joseph Sardin)이 프랑스 마르텔의 증기열차 첫 객차에서 녹음한 CC0 음원 *Steam Locomotive #2*를 사용했다. 그 주행음 위에 화면 속 밸브, 삽, 구동륜의 움직임에 맞춰 기적과 삽질 소리, 배기음을 합성했다. [열차 녹음 원본](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[전체 출처·도면 스캔·원작자·이용 조건](production/credits.md)

## 디테일을 만든 과정

1. **도면의 치수를 조립 규칙으로 옮겼다.** 1890년 기술서에서 캔틸레버 한쪽 팔의 길이 680피트와 양팔 사이 연결 경간 350피트를 가져와 미터로 환산했다. 같은 기준 좌표에서 강관·격자 부재·화강암 교각을 만들고, 시공 컷에서는 각 부재 묶음에 등장 프레임을 지정했다. 그래서 양쪽에서 뻗던 철골이 마지막에 선로 높이에서 만난다. [교량 조립 코드](../src/forth/structure.py)
2. **기관차는 옆모습부터 맞췄다.** 기록 사진 DP 108475에 가깝게 카메라를 놓자 운전실 지붕이 길고 두 바퀴 덮개가 떨어져 보이는 차이가 드러났다. 지붕을 짧고 둥글게 말고, 큰 바퀴 위를 길게 덮는 옆판과 아래로 벌어지는 연기실 받침을 다시 만들었다. 보일러의 매연은 굴뚝 뒤쪽에, 물자국은 띠와 밸브 받침 아래에, 광택은 닦이는 옆면에 배치했다. [기관차 윤곽](../src/train/archive_profile.py) · [보일러 재질](../src/train/patina.py)
3. **접촉하는 부품은 같은 운동식을 쓴다.** 열차가 프레임당 0.48m 전진하면 반지름 0.965m인 구동륜은 약 0.497라디안 회전한다. 두 바퀴의 크랭크핀과 이들을 잇는 연결봉을 그 각도로 움직였다. 굴뚝 배기와 소리도 바퀴 한 바퀴에 네 번, 초당 약 7.6회로 맞췄다. 기적과 실린더 배수밸브의 증기는 각각 작동하는 프레임에서만 나온다. [운동·촬영 설정](../src/photography.py) · [승무원과 증기](../src/train/life.py)
4. **접사는 물체가 만나는 곳에 두었다.** 객차 유리를 창틀에서 약 11cm 안으로 들여 창턱에 그림자가 생기고, 사선으로 볼 때 칸막이와 차양이 보이게 했다. 운전실에는 실제 깊이를 가진 화구와 수위계를 배치해 화구 빛이 손과 배관에 닿도록 했다. 교각에서는 강철 받침판을 쌓고 고정 볼트를 박았다. 화강암의 젖은 자리는 조수면 높이를 기준으로 색과 거칠기가 함께 바뀐다. [객차 단면](../src/train/coaches.py) · [선로·교각](../src/forth/ironwork.py)
5. **카메라와 소리를 따로 검증했다.** 기관차를 따라가는 102프레임에서는 매 프레임 카메라에서 차체의 여덟 지점까지 시선을 검사해 철골에 가리는 구간을 고쳤다. 음향에는 프랑스 마르텔에서 실제 증기열차의 첫 번째 객차에서 녹음한 주행음을 썼고, 기적·증기·석탄 삽질은 화면에 맞춰 합성했다. [102프레임 시야 검사](../scripts/check_scene.py) · [음향 제작 코드](../scripts/build_sound.py)

![왼쪽은 초기 기관차, 오른쪽은 수정본. 아래쪽 확대 이미지에서 보일러 얼룩과 연기실 받침의 곡선을 비교할 수 있다.](images/locomotive-comparison.jpg)

*기준 장면의 172프레임. 카메라·조명·셔터·노출을 고정해 실루엣과 표면의 변화가 드러나게 했다. 배포 영상은 열차 속도와 카메라 경로를 새로 설정했다.* [비교 렌더 코드](../scripts/compare.py)

## 열 컷 살펴보기

프레임은 1부터 시작하며 각 범위는 양 끝을 포함한다.

| 프레임 | 화면에서 확인할 부분 |
| --- | --- |
| 1–56 / 57–144 | 공구에 눌리며 짧고 넓어지는 리벳 머리 / 교각에서 양쪽으로 뻗어 만나는 철골 |
| 145–230 / 231–332 | 선로 옆에서 카메라가 조금씩 방향을 바꾸는 사이 가까워지는 열차 / 차체와 함께 움직이며 바라보는 연기실문과 보일러 이음매 |
| 333–410 / 411–476 | 구동륜 두 개를 잇는 연결봉 / 운전실의 압력계, 유리 수위계와 화부의 삽 |
| 477–572 / 573–616 | 철골 사이로 보이는 기관차와 배기 / 강에서 올려다본 선로와 객차의 크기 |
| 617–666 / 667–768 | 화강암 교각 위 받침판과 물때 / 교량의 세 탑이 차례로 겹쳐 보이는 포스만 전경 |

[시공 장면](images/bridge-assembly.jpg) · [구동륜 접사](images/driving-wheels.jpg) · [운전실](images/footplate.jpg) · [교각 받침](images/pier-bearing.jpg) · [포스만 전경](images/estuary.jpg)

[단계별 제작 과정과 코드 · 영어](production/workflow.md)

## 열거나 다시 렌더하기

저장소를 복제한 뒤 루트에서 `git lfs pull`을 실행하면 영상과 Blender 파일을 받을 수 있다. [완성 장면](../scenes/north-british-express.blend)을 열고 타임라인에서 위 프레임으로 이동하면 각 컷의 카메라 구도를 볼 수 있다. 아래 명령은 저장소 루트에서 실행한다.

Blender 5.2, FFmpeg의 `ffmpeg`와 `ffprobe`, NumPy와 Pillow가 설치된 Python을 준비한다. 지형 데이터는 들어 있으므로 일반 빌드에서는 지도를 다시 다운로드할 필요가 없다. 지도 서비스에서 지형을 다시 추출할 때만 SciPy와 mapbox-vector-tile이 추가로 필요하다.

```sh
# 소스로 교량의 기준 장면과 완성 장면 생성
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py

# 제공된 완성 장면으로 다시 촬영할 때는 여기서 시작
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

구동륜의 움직임을 바꿀 때는 속도, 바퀴 반지름, 배기 박자를 함께 조정한다. 카메라만 바꿀 때는 같은 3D 장면을 다시 사용할 수 있다. [프로젝트 소스](../src/) · [제작 스크립트](../scripts/)

## 출력과 실측

4K 마스터는 **3840×2160, 24fps, 768프레임**, 음향은 **48kHz 스테레오**다. Blender MCP가 AWS에서 4K 구간을 병렬 렌더했다. 최종 기관차 형상을 반영한 뒤쪽 624프레임은 작업 제출부터 마지막 결과 저장까지 **27분 5초**가 걸렸다. 앞 144프레임의 첫 제출부터 뒤쪽 구간 완료까지의 경과 시간은 **47분 52초**이며 수정 작업과 대기가 포함된다. 완성 구간 36개의 색보정·제목·음향 합성과 4K 인코딩에는 별도로 **3분 3초**가 걸렸다. 두 해상도의 배포 영상을 끝까지 디코딩해 프레임 시각, 빈 화면·반복 프레임, 음향 길이를 검사했다. [렌더·검수 실측 기록](production/performance.json)
