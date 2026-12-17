import streamlit as st
import requests
from datetime import datetime, timedelta, timezone
import folium
from streamlit_folium import st_folium
import pandas as pd
import altair as alt
import math
from collections import Counter
import ephem
import re
import time
import random
#------------------------------------------------------------------------------
# KHỐI A — DÁN NGAY DƯỚI DÒNG "import ephem" (dòng 9, đầu file)
# ------------------------------------------------------------------------------
import os
import functools
from google import genai
from google.genai import types as genai_types

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
_astro_ai_client = genai.Client(api_key=GEMINI_API_KEY)

# Cùng danh sách model fallback như app_ai.py — sửa ở đây nếu bạn đổi model.
ASTRO_AI_MODEL_CANDIDATES = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
]
# ------------------------------------------------------------------------------ (hết KHỐI A)
# --- CƠ SỞ DỮ LIỆU ĐỊA ĐIỂM ---
LOCATION_DATABASE = {
    "1. Jogashima 馬の背, Kanagawa": [35.1313, 139.6179],
    "2. Tateyama ゴルフ場, Chiba": [34.9517, 139.8103],
    "3. Shirahama 白浜の屏風岩, Chiba": [34.9088, 139.8294],
    "4. Onjuku 大波月海岸, Chiba": [35.1795, 140.3729],
    "5. Isumi 雀島, Chiba": [35.3196, 140.4091],
    "6. Manazuru 真鶴岬, Kanagawa": [35.1408, 139.1609],
    "7. Shimoda 灯台, Shizuoka": [34.6588, 138.9868],
    "8. Cape Aiai 愛の鐘, Shizuoka": [34.6073, 138.8284],
    "9. Matsuzaki 千貫門ビーチ, Shizuoka": [34.7213, 138.7431],
    "10. Okuoikojo 奥大井湖上駅展望台, Shizuoka": [35.1704, 138.1811],
    "11. Asagiri Plateau 朝霧高原, Shizuoka": [35.4224, 138.5927],
    "12. Shoji-ko, Yamanashi": [35.4912, 138.6049],
    "13. Hanamomo-no-sato, Nagano": [35.4457, 137.6617],
    "14. Ontake 御嶽山, Nagano": [35.8989, 137.4887],
    "15. Kamikochi 上高地, Nagano": [36.2502, 137.6392],
    "16. Enzan-so 燕山荘/イルカ岩, Nagano": [36.3991, 137.7151],
    "17. Utsukushihara 美ヶ原, Nagano": [36.2274, 138.1296],
    "18. JAXA宇宙アンテナ, Nagano": [36.1408, 138.3537],
    "19. カラマツの丘 Tsumagoi, Gunma": [36.4773, 138.4646],
    "20. Yugama/Shibutoge 渋峠, Gunma": [36.6534, 138.5274],
    "21. Sakura 上発知のシダレザクラ, Gunma": [36.7325, 139.0601],
    "22. Oku-Nikko 湯ノ湖畔, Tochigi": [36.8036, 139.4236],
    "23. Hoshinomura 天地人橋, Fukushima": [37.3427, 140.6756],
    "24. Azuma-kofuji 浄土平, Fukushima": [37.7230, 140.2551],
    "25. Okama 御釜, Zao, Miyagi": [38.1361, 140.4468],
    "26. Higashinamekawa 東滑川海浜緑地, Ibaraki": [36.6144, 140.6802],
    "27. Okutama 奥多摩湖, Tokyo": [35.7920, 139.0475],
    "28. Choshi Inubosaki 犬吠埼灯台, Chiba": [35.7077, 140.8685],
    "29. Kujukuri Beach 九十九里浜, Chiba": [35.5002, 140.4315],
    "30. Awa Shirahama 安房白浜港灯台, Chiba": [34.9146, 139.9355],
    "31. Oarai Isosaki 神磯の鳥居, Ibaraki": [36.3151, 140.5894],
    "32. Fukuroda Falls 袋田の滝, Ibaraki": [36.7641, 140.4062],
    "33. Plateau Satomi プラトーさとみ, Ibaraki": [36.7992, 140.5364],
    "34. Oze Numata 尾瀬ヶ原, Gunma": [36.9306, 139.2150],
    "35. Tanbara Highlands 玉原高原, Gunma": [36.7833, 139.0830],
    "36. Chichibu Misotsuchi 三十槌氷柱周辺, Saitama": [35.9563, 138.9255],
    "37. Nakatsu Gorge 中津峡, Saitama": [35.9977, 139.0124],
    "38. Kozushima Maehama 前浜海岸, Tokyo": [34.2086, 139.1358],
    "39. Mikurajima Observatory 御蔵島展望地, Tokyo": [33.8740, 139.5950],
    "40. Hachijojima Nambara 南原千畳岩海岸, Tokyo": [33.1003, 139.7706],
    "41. Yamanakako Panorama 山中湖パノラマ台, Yamanashi": [35.4154, 138.8758],
    "42. Kiyosato Seisenryo 清泉寮, Yamanashi": [35.9245, 138.4214],
    "43. Shindo Pass 新道峠, Yamanashi": [35.5466, 138.7318],
    "44. Nobeyama Radio Observatory 野辺山, Nagano": [35.9414, 138.4704],
    "45. Takabocchi Highlands 高ボッチ高原, Nagano": [36.1319, 138.0350],
    "46. Soni Highlands 曽爾高原, Nara": [34.5346, 136.1506],
    "47. Norikura Tatamidaira 乗鞍畳平, Gifu": [36.1068, 137.5538],
    "48. Hirayu Pass 平湯峠, Gifu": [36.1808, 137.5303],
    "49. Shinhotaka Ropeway 新穂高, Gifu": [36.2854, 137.5743],
    "50. Shirakawago, Gifu": [36.2573, 136.9060],
    "51. Chirihama Beach 千里浜なぎさドライブウェイ, Ishikawa": [36.8157, 136.7448],
    "52. Mikatagoko Rainbow Line 三方五湖, Fukui": [35.5945, 135.8824],
    "53. Kumano Oni-ga-jo 鬼ヶ城, Mie": [33.8930, 136.1113],
    "54. Daiozaki Lighthouse 大王崎, Mie": [34.2708, 136.8964],
    "55. Odaigahara Driveway 大台ヶ原, Nara": [34.1856, 136.1090],
    "56. Tenkawa Miroku Pass 天川村, Nara": [34.2460, 135.8680],
    "57. Nishiharima Observatory 西はりま天文台, Hyogo": [35.0258, 134.3553],
    "58. Bisei Observatory 美星天文台, Okayama": [34.6712, 133.5483],
    "59. Hiruzen Highlands 蒜山高原, Okayama": [35.2770, 133.6740],
    "60. Tottori Sand Dunes 鳥取砂丘, Tottori": [35.5397, 134.2383],
    "61. Misasa Onsen 三朝温泉周辺, Tottori": [35.4105, 133.8924],
    "62. Akiyoshidai Karst 秋吉台, Yamaguchi": [34.2576, 131.3070],
    "63. Shikoku Karst 四国カルスト, Ehime": [33.3804, 132.9536],
    "64. Ashizuri Cape 足摺岬, Kochi": [32.7196, 133.0182],
    "65. Sata Cape 佐多岬, Kagoshima": [30.9924, 130.6595],
    "66. Aso Kusasenri 草千里ヶ浜, Kumamoto": [32.8845, 131.0808],
    "67. Daikanbo 大観峰, Kumamoto": [32.99963, 131.0671],
    "68. Ikitsuki Island 生月島, Nagasaki": [33.3720, 129.3988],
    "69. Yobuko Cape Hado 波戸岬, Saga": [33.5528, 129.8527],
    "70. Amaterasu Railway 高千穂, Miyazaki": [32.7147, 131.3083],
    "71. Cape Toi 都井岬, Miyazaki": [31.3674, 131.3458],
    "72. Kaimondake 開聞岳周辺, Kagoshima": [31.1805, 130.5284],
    "73. Yoron Island 百合ヶ浜, Kagoshima": [27.0452, 128.4246],
    "74. Ishigaki Hirakubozaki 平久保崎, Okinawa": [24.6053, 124.3427],
    "75. Tamatorizaki Observatory 玉取崎展望台, Okinawa": [24.4553, 124.2520],
    "76. Iriomote Hoshizuna Beach 星砂の浜, Okinawa": [24.4078, 123.7575],
    "77. Hateruma Observatory 波照間島, Okinawa": [24.0558, 123.8060],
    "78. Cape Zanpa 残波岬, Okinawa": [26.4360, 127.7045],
    "79. Kouri Bridge 古宇利大橋, Okinawa": [26.7069, 128.0188],
    "80. Cape Hedo 辺戸岬, Okinawa": [26.8716, 128.2695],
    "81. Miyakojima Higashi-Hennazaki 東平安名崎, Okinawa": [24.7353, 125.4672],
    "82. Kurima Bridge 来間大橋, Okinawa": [24.7248, 125.2478],
    "83. Aogashima Observatory 青ヶ島展望公園, Tokyo": [32.4542, 139.7618],
    "84. Niijima Habushiura 羽伏浦海岸, Tokyo": [34.3872, 139.2878],
    "85. Shikinejima Tomari Beach 泊海岸, Tokyo": [34.3265, 139.2158],
    "86. Ogasawara Weather Station 小笠原, Tokyo": [27.0944, 142.1917],
    "87. Kirigamine Highlands 霧ヶ峰, Nagano": [36.1030, 138.1946],
    "88. Shirakoma Pond 白駒池, Nagano": [36.0510, 138.3597],
    "89. Yachiho Plateau 八千穂高原, Nagano": [36.0694, 138.3806],
    "90. Senjojiki Cirque 千畳敷カール, Nagano": [35.7725, 137.8173],
    "91. Happo Pond 八方池, Nagano": [36.6940, 137.7844],
    "92. Tsugaike Nature Park 栂池自然園, Nagano": [36.7582, 137.8758],
    "93. Hakuba Iwatake 白馬岩岳, Nagano": [36.7167, 137.8594],
    "94. Shiga Highlands 志賀高原, Nagano": [36.7182, 138.4921],
    "95. Mt. Myoko 妙高高原, Niigata": [36.8917, 138.1708],
    "96. Yahiko Skyline 弥彦山, Niigata": [37.7052, 138.8178],
    "97. Senami Coast 瀬波海岸, Niigata": [38.2410, 139.4628],
    "98. Gassan Hachigome 月山八合目, Yamagata": [38.5484, 140.0264],
    "99. Toriumi Observatory 鳥海山鉾立, Akita": [39.0933, 140.0497],
    "100. Cape Tappi 龍飛崎, Aomori": [41.2570, 140.3495],

    "101. Cape Notoro 能取岬, Hokkaido": [44.0174, 144.2740],
    "102. Lake Mashu 摩周湖, Hokkaido": [43.5763, 144.5360],
    "103. Bihoro Pass 美幌峠, Hokkaido": [43.7398, 144.2570],
    "104. Lake Kussharo 屈斜路湖, Hokkaido": [43.6110, 144.3320],
    "105. Cape Kiritappu 霧多布岬, Hokkaido": [43.0808, 145.1174],
    "106. Cape Erimo 襟裳岬, Hokkaido": [41.9272, 143.2473],
    "107. Notsuke Peninsula 野付半島, Hokkaido": [43.5765, 145.2765],
    "108. Lake Saroma サロマ湖, Hokkaido": [44.1257, 143.9060],
    "109. Shiretoko Pass 知床峠, Hokkaido": [44.0702, 145.1110],
    "110. Cape Kamui 神威岬, Hokkaido": [43.3318, 140.3495],
    "111. Omazaki 大間崎, Aomori": [41.5265, 140.9125],
    "112. Hotokegaura 仏ヶ浦, Aomori": [41.3273, 140.8365],
    "113. Lake Towada 十和田湖, Aomori": [40.4405, 140.8885],
    "114. Hakkoda 八甲田山, Aomori": [40.6530, 140.8770],
    "115. Nyuto Onsen 乳頭温泉郷, Akita": [39.7992, 140.8020],
    "116. Tazawako 田沢湖, Akita": [39.7264, 140.6954],
    "117. Oga Nyudozaki 入道崎, Akita": [39.9922, 139.7105],
    "118. Jodogahama 浄土ヶ浜, Iwate": [39.6440, 141.9800],
    "119. Kitayamazaki 北山崎, Iwate": [40.0715, 141.9472],
    "120. Ryusendo 龍泉洞周辺, Iwate": [39.8442, 141.8370],
    "121. Naruko Gorge 鳴子峡, Miyagi": [38.7480, 140.7190],
    "122. Izunuma 伊豆沼, Miyagi": [38.7350, 141.1030],
    "123. Mt. Haguro 羽黒山, Yamagata": [38.7025, 139.9838],
    "124. Funagata-yama 船形山展望台, Miyagi": [38.6430, 140.5870],
    "125. Tadami Bridge 只見線第一橋梁, Fukushima": [37.3445, 139.3150],
    "126. Goshikinuma 五色沼, Fukushima": [37.6550, 140.0720],
    "127. Inawashiro Lake 猪苗代湖, Fukushima": [37.5460, 140.1040],
    "128. Amaharashi Coast 雨晴海岸, Toyama": [36.8174, 137.0452],
    "129. Tateyama Murodo 室堂, Toyama": [36.5776, 137.6064],
    "130. Shogawa Gorge 庄川峡, Toyama": [36.5860, 136.9710],
    "131. Mitsukejima 見附島, Ishikawa": [37.3961, 137.2474],
    "132. Senmaida 白米千枚田, Ishikawa": [37.4252, 136.9996],
    "133. Rokkozaki 禄剛崎, Ishikawa": [37.5289, 137.3261],
    "134. Hakusan Chokaisanso 白山チブリ尾根避難小屋, Ishikawa": [36.1560, 136.7490],
    "135. Ena Ravine Bridge 恵那峡大橋展望台, Gifu": [35.4859, 137.4118],
    "136. Daibo Pass 大望峠, Nagano": [36.7340, 137.9660],
    "137. Norikura Kogen 乗鞍高原, Nagano": [36.1145, 137.6130],
    "138. Shirouma Oike 白馬大池, Nagano": [36.8280, 137.7860],
    "139. Nojimazaki 野島崎, Chiba": [34.9013, 139.8882],
    "140. Kobentenjima 小弁天島, Chiba": [35.1134, 140.1988],
    "141. Izumo Hinomisaki 日御碕, Shimane": [35.4322, 132.6290],
    "142. Lake Shinji 宍道湖, Shimane": [35.4560, 132.9760],
    "143. Hashiguiiwa 橋杭岩, Wakayama": [33.4754, 135.7830],
    "144. Takeda Castle 竹田城跡, Hyogo": [35.3004, 134.8290],
    "145. Ine Funaya 伊根の舟屋, Kyoto": [35.6730, 135.2910],
    "146. Nima Sand Museum 仁摩サンドミュージアム, Shimane": [35.1230, 132.4940],
    "147. Shionomisaki Cape 潮岬, Wakayama": [33.4364, 135.7706],
    "148. Nariai-ji Temple 成相寺展望台, Kyoto": [35.5968, 135.2013],
    "149. Kumihama Bay 久美浜湾, Kyoto": [35.6180, 134.9030],
    "150. Kashiwajima 柏島, Kochi": [32.7492, 132.6278],
    "151. Tsunoshima Bridge 角島大橋, Yamaguchi": [34.3578, 130.8398],
    "152. Motonosumi Shrine 元乃隅神社, Yamaguchi": [34.3435, 131.0387],
    "153. Chichibugahama 父母ヶ浜, Kagawa": [34.2138, 133.6397],
    "154. Cape Muroto 室戸岬, Kochi": [33.2514, 134.1757],
    "155. Ouchi-juku 大内宿, Fukushima": [37.3384, 139.8478],
    "156. Hoshitoge Rice Terraces 星峠の棚田, Niigata": [37.0873, 138.6875],
    "157. Lake Hibara 桧原湖, Fukushima": [37.6902, 140.0605],
    "158. Cape Shiriya 尻屋崎, Aomori": [41.4295, 141.4726],
    "159. Lake Ogawara 小川原湖, Aomori": [40.8068, 141.2933],
    "160. Cape Nosappu 納沙布岬, Hokkaido": [43.3845, 145.8178],
    "161. Cape Chikyu 地球岬, Hokkaido": [42.3158, 140.9803],
    "162. Lake Onneto オンネトー, Hokkaido": [43.2752, 143.3190],
    "163. Shirogane Blue Pond 青い池, Hokkaido": [43.4934, 142.6188],
    "164. Cape Esan 恵山岬, Hokkaido": [41.8065, 141.1667],
    "165. Koganezaki 黄金崎, Shizuoka": [34.7646, 138.7635],
    "166. Gokayama Ainokura 五箇山相倉集落, Toyama": [36.4259, 136.9357],
    "167. Mikuni Pass 三国峠, Hokkaido": [43.6408, 143.1754],
    "168. Oirase Stream 奥入瀬渓流, Aomori": [40.5228, 140.9344],
    "169. Tanesashi Coast 種差海岸, Aomori": [40.4746, 141.6047],
    "170. Kabushima Shrine 蕪島神社, Aomori": [40.5410, 141.5575],
    "171. Genbikei Gorge 厳美渓, Iwate": [38.9870, 141.1076],
    "172. Mt. Kurikoma 栗駒山, Miyagi": [38.9615, 140.7886],
    "173. Tengendai 天元台高原, Yamagata": [37.8820, 139.9940],
    "174. Bandai-san 磐梯山, Fukushima": [37.6008, 140.0722],
    "175. Akan International Crane 釧路湿原, Hokkaido": [43.0560, 144.2560],
    "176. Lake Akan 阿寒湖, Hokkaido": [43.4380, 144.0950],
    "177. Cape Ochiishi 落石岬, Hokkaido": [43.1700, 145.5100],
    "178. Lake Toya 洞爺湖, Hokkaido": [42.5970, 140.8540],
    "179. Noboribetsu Jigokudani 登別地獄谷, Hokkaido": [42.4940, 141.1510],
    "180. Muroto Geopark 室戸ジオパーク, Kochi": [33.3140, 134.1580],
    "181. Sadamisaki Peninsula 佐田岬, Ehime": [33.3440, 132.0230],
    "182. Mt. Ishizuchi 石鎚山, Ehime": [33.7650, 133.1180],
    "183. Iya Valley 祖谷のかずら橋, Tokushima": [33.8730, 133.8340],
    "184. Naruto Whirlpools 鳴門海峡, Tokushima": [34.2380, 134.6540],
    "185. Mt. Tsurugi 剣山, Tokushima": [33.8560, 134.0930],
    "186. Sandankyo Gorge 三段峡, Hiroshima": [34.6570, 132.2530],
    "187. Tomonoura 鞆の浦, Hiroshima": [34.3820, 133.3790],
    "188. Sandanbeki 三段壁, Wakayama": [33.6760, 135.3480],
    "189. Nachi Falls 那智の滝, Wakayama": [33.6750, 135.8920],
    "190. Koyasan 高野山奥之院, Wakayama": [34.2190, 135.5940],
    "191. Amanohashidate 天橋立, Kyoto": [35.5670, 135.1950],
    "192. Kinosaki Onsen 城崎温泉, Hyogo": [35.6320, 134.8080],
    "193. Hyonosen Ridge 氷ノ山, Hyogo": [35.3520, 134.4540],
    "194. Shodoshima Olive Park 小豆島, Kagawa": [34.4840, 134.2980],
    "195. Tsurugi Highlands 剣山スーパー林道, Tokushima": [33.8020, 134.0150],
    "196. Higashi-Aka Island 渡嘉敷島東阿嘉, Okinawa": [26.1860, 127.3520],
    "197. Shimanto River 四万十川, Kochi": [33.0030, 132.9340],
    "198. Cape Soya 宗谷岬, Hokkaido": [45.5215, 141.9367],
    "199. Kunimigaoka 国見ヶ丘, Miyazaki": [32.7510, 131.3300],
    "200. Kirishima Shrine 霧島神宮, Kagoshima": [31.8590, 130.8710],
    "201. Yakushima Shiratani 屋久島, Kagoshima": [30.3450, 130.5690],
    "202. Amami Oshima 奄美大島, Kagoshima": [28.3750, 129.4670],
    "203. Yonaguni Island 与那国島, Okinawa": [24.4500, 122.9800],
    "204. Iriomote Jungle カヌーツアー, Okinawa": [24.3500, 123.8500],
    "205. Okunoshima Rabbit 大久野島, Hiroshima": [34.3050, 132.9930],
    "206. Mitani Valley 三谷峡, Okayama": [34.8560, 133.7250],
    "207. Uradome Coast 浦富海岸, Tottori": [35.5880, 134.4600],
    "208. Izumo Taisha 出雲大社, Shimane": [35.4010, 132.6850],
    "209. Nita Pass 仁多峠, Shimane": [35.2610, 133.0840],
    "210. Oki Islands 隠岐の島, Shimane": [36.2160, 133.2330],
    "211. Dogo Islands 隠岐・島後, Shimane": [36.2500, 133.3000],
    "212. Ise Jingu 伊勢神宮, Mie": [34.4600, 136.7230],
    "213. Observation Tower ガーデンタワー, Yamanashi": [35.4433, 138.6023],
    "214. Gujo Hachiman 郡上八幡, Gifu": [35.7480, 136.9550],
    "215. Magome-juku 馬籠宿, Gifu": [35.4950, 137.5670],
    "216. Bessan Plateau 別山高原, Ishikawa": [36.0830, 136.7050],
    "217. Eiheiji Temple 永平寺, Fukui": [36.0540, 136.3570],
    "218. Tojinbo 東尋坊, Fukui": [36.2370, 136.1260],
    "219. Lake Biwa Biwako Terrace 琵琶湖, Shiga": [35.2090, 135.9180],
    "220. Mt. Ibuki Summit 伊吹山頂, Shiga": [35.4200, 136.4060],
    "221. Gozaisho Summit 御在所岳, Mie": [35.0120, 136.4380],
    "222. Iide Mountains 飯豊連峰, Yamagata": [37.8520, 139.7830],
    "223. Karasawa Cirque 涸沢カール, Nagano": [36.2944, 137.6619],
    "224. Dorokyo Gorge 瀞峡, Wakayama": [33.9070, 135.8500],
    "225. Awaji Southern Cape 淡路島南端, Hyogo": [34.2650, 134.8930],
    "226. Tottori Daisen 大山, Tottori": [35.3780, 133.5350],
    "227. Tsuno Plateau 津野山高原, Kochi": [33.4120, 133.0560],
    "228. Kawakami Village 川上村星空, Nara": [34.0560, 135.9740],
    "229. Miyajima 厳島神社, Hiroshima": [34.2970, 132.3190],
    "230. Kintaikyo Bridge 錦帯橋, Yamaguchi": [34.1670, 132.1790],
    "231. Kotohira-gu 金刀比羅宮, Kagawa": [34.1810, 133.8050],
    "232. Oboke Gorge 大歩危峡, Tokushima": [33.9120, 133.8420],
    "233. Daisetsuzan Asahidake 大雪山旭岳, Hokkaido": [43.6700, 142.8540],
    "234. Katsurahama Beach 桂浜, Kochi": [33.4980, 133.5710],
    "235. Hinokage Starfield 日之影星空, Miyazaki": [32.6290, 131.3870],
    "236. Sefuri Summit 脊振山頂, Fukuoka": [33.4280, 130.3060],
    "237. Sefuri Highlands 脊振山系, Saga": [33.3810, 130.1820],
    "238. Tara Highland 多良岳, Saga": [33.0610, 130.1700],
    "239. Unzen Nita Pass 雲仙仁田峠, Nagasaki": [32.7540, 130.2700],
    "240. Kuju Highlands 久住高原, Oita": [32.9880, 131.2400],
    "241. Ichifusa Highland 一房高原, Kumamoto": [32.3410, 130.9830],
    "242. Usuki Stone Buddhas 臼杵石仏, Oita": [33.0900, 131.7850],
    "243. Sakurajima East Coast 桜島有村溶岩展望所, Kagoshima": [31.5784, 130.6595],
    "244. Yanbaru Forest 与那覇岳, Okinawa": [26.7210, 128.2270],
    "245. Sefa-utaki 斎場御嶽, Okinawa": [26.1730, 127.8280],
    "246. Cape Manzamo 万座毛, Okinawa": [26.5040, 127.8500],
    "247. Aguni Island 粟国島, Okinawa": [26.5930, 127.2350],
    "248. Kume Island 久米島, Okinawa": [26.3390, 126.7860],
    "249. Zakimi Castle 座喜味城跡, Okinawa": [26.4110, 127.7420],
    "250. Cape Maeda 真栄田岬, Okinawa": [26.4460, 127.7800],

    # ── 251-266: 追加地点 ────────────────────────────────────────────────────────
    # Chiba
    "251. Isumi Railway Crossing いすみ鉄道第二五之町踏切, Chiba": [35.2827, 140.2973],
    "252. Oyama Senmaida 大山千枚田, Chiba": [35.1300, 139.9740],
    "253. Tonami no Torii 東浪見の鳥居, Chiba": [35.3357, 140.3941],
    # Toyama
    "254. Asahi Funakawa あさひ舟川「春の四重奏」, Toyama": [36.9610, 137.5580],
    # Ishikawa
    "255. Mawaki Ruins 真脇遺跡, Ishikawa": [37.2838, 137.1780],
    "256. Hoshi no Kanrankan 星の観察館, Ishikawa": [36.1880, 136.6680],
    "257. Hakusan Tenbodai 白山展望台, Ishikawa": [36.1350, 136.7720],
    # Fukushima
    "258. Shikanotsuno Observatory 鹿角平天文台, Fukushima": [36.9820, 140.5299],
    "259. Koriyama Nunobiki Wind Farm 郡山布引風の高原, Fukushima": [37.5064, 140.3260],
    "260. Bandaisan Viewpoint 磐梯山眺望箇所, Fukushima": [37.5680, 140.1360],
    "261. Kaneyama Fureai Square かねやまふれあい広場, Fukushima": [37.4160, 139.5770],
    # Gunma
    "262. Ueno Sky Bridge 上野スカイブリッジ, Gunma": [36.0720, 138.7771],
    "263. Kurabuchi Children くらぶちこども天文台, Gunma": [36.4164, 138.7779],
    "264. Kozumaki Ranch Observatory 神津牧場天文台, Gunma": [36.3460, 138.8200],
    "265. Takane Observatory 高根展望台, Gunma": [36.5800, 139.0400],
    # Niigata
    "266. Okutadami Dam 奥只見ダム, Niigata": [37.0730, 139.1050],
    "267. Oshima Mihara-yama 三原山頂上, Tokyo": [34.7384, 139.3800],
    "268. Oshima Habu Port 波浮港, Tokyo": [34.6873, 139.4363],
    "269. Minami-Daito Island 南大東島, Okinawa": [25.8470, 131.2330],
}

# Quận/huyện/thành phố của từng địa điểm — KHÔNG hiện ra giao diện, chỉ dùng khi user search (vd "miura")
LOCATION_AREA = {
    '1. Jogashima 馬の背, Kanagawa': 'Miura-shi',
    '2. Tateyama ゴルフ場, Chiba': 'Tateyama-shi',
    '3. Shirahama 白浜の屏風岩, Chiba': 'Minamiboso-shi',
    '4. Onjuku 大波月海岸, Chiba': 'Onjuku-machi',
    '5. Isumi 雀島, Chiba': 'Isumi-shi',
    '6. Manazuru 真鶴岬, Kanagawa': 'Manazuru-machi',
    '7. Shimoda 灯台, Shizuoka': 'Shimoda-shi',
    '8. Cape Aiai 愛の鐘, Shizuoka': 'Minamiizu-cho',
    '9. Matsuzaki 千貫門ビーチ, Shizuoka': 'Matsuzaki-cho',
    '10. Okuoikojo 奥大井湖上駅展望台, Shizuoka': 'Kawanehon-cho',
    '11. Asagiri Plateau 朝霧高原, Shizuoka': 'Fujinomiya-shi',
    '12. Shoji-ko, Yamanashi': 'Fujikawaguchiko-machi',
    '13. Hanamomo-no-sato, Nagano': 'Achi-mura',
    '14. Ontake 御嶽山, Nagano': 'Kiso-machi',
    '15. Kamikochi 上高地, Nagano': 'Matsumoto-shi',
    '16. Enzan-so 燕山荘/イルカ岩, Nagano': 'Azumino-shi',
    '17. Utsukushihara 美ヶ原, Nagano': 'Matsumoto-shi',
    '18. JAXA宇宙アンテナ, Nagano': 'Saku-shi',
    '19. カラマツの丘 Tsumagoi, Gunma': 'Tsumagoi-mura',
    '20. Yugama/Shibutoge 渋峠, Gunma': 'Nakanojo-machi',
    '21. Sakura 上発知のシダレザクラ, Gunma': 'Katashina-mura',
    '22. Oku-Nikko 湯ノ湖畔, Tochigi': 'Nikko-shi',
    '23. Hoshinomura 天地人橋, Fukushima': 'Hirata-mura',
    '24. Azuma-kofuji 浄土平, Fukushima': 'Fukushima-shi',
    '25. Okama 御釜, Zao, Miyagi': 'Zao-machi',
    '26. Higashinamekawa 東滑川海浜緑地, Ibaraki': 'Hitachi-shi',
    '27. Okutama 奥多摩湖, Tokyo': 'Okutama-machi',
    '28. Choshi Inubosaki 犬吠埼灯台, Chiba': 'Choshi-shi',
    '29. Kujukuri Beach 九十九里浜, Chiba': 'Kujukuri-machi',
    '30. Awa Shirahama 安房白浜港灯台, Chiba': 'Minamiboso-shi',
    '31. Oarai Isosaki 神磯の鳥居, Ibaraki': 'Oarai-machi',
    '32. Fukuroda Falls 袋田の滝, Ibaraki': 'Daigo-machi',
    '33. Plateau Satomi プラトーさとみ, Ibaraki': 'Hitachiota-shi',
    '34. Oze Numata 尾瀬ヶ原, Gunma': 'Katashina-mura',
    '35. Tanbara Highlands 玉原高原, Gunma': 'Numata-shi',
    '36. Chichibu Misotsuchi 三十槌氷柱周辺, Saitama': 'Chichibu-shi',
    '37. Nakatsu Gorge 中津峡, Saitama': 'Chichibu-shi',
    '38. Kozushima Maehama 前浜海岸, Tokyo': 'Kozushima-mura',
    '39. Mikurajima Observatory 御蔵島展望地, Tokyo': 'Mikurajima-mura',
    '40. Hachijojima Nambara 南原千畳岩海岸, Tokyo': 'Hachijo-machi',
    '41. Yamanakako Panorama 山中湖パノラマ台, Yamanashi': 'Yamanakako-mura',
    '42. Kiyosato Seisenryo 清泉寮, Yamanashi': 'Hokuto-shi',
    '43. Shindo Pass 新道峠, Yamanashi': 'Fujikawaguchiko-machi',
    '44. Nobeyama Radio Observatory 野辺山, Nagano': 'Minamimaki-mura',
    '45. Takabocchi Highlands 高ボッチ高原, Nagano': 'Shiojiri-shi',
    '46. Soni Highlands 曽爾高原, Nara': 'Soni-mura',
    '47. Norikura Tatamidaira 乗鞍畳平, Gifu': 'Takayama-shi',
    '48. Hirayu Pass 平湯峠, Gifu': 'Takayama-shi',
    '49. Shinhotaka Ropeway 新穂高, Gifu': 'Takayama-shi',
    '50. Shirakawago, Gifu': 'Shirakawa-mura',
    '51. Chirihama Beach 千里浜なぎさドライブウェイ, Ishikawa': 'Hakui-shi',
    '52. Mikatagoko Rainbow Line 三方五湖, Fukui': 'Mihama-cho',
    '53. Kumano Oni-ga-jo 鬼ヶ城, Mie': 'Kumano-shi',
    '54. Daiozaki Lighthouse 大王崎, Mie': 'Shima-shi',
    '55. Odaigahara Driveway 大台ヶ原, Nara': 'Kamikitayama-mura',
    '56. Tenkawa Miroku Pass 天川村, Nara': 'Tenkawa-mura',
    '57. Nishiharima Observatory 西はりま天文台, Hyogo': 'Sayo-cho',
    '58. Bisei Observatory 美星天文台, Okayama': 'Ibara-shi',
    '59. Hiruzen Highlands 蒜山高原, Okayama': 'Maniwa-shi',
    '60. Tottori Sand Dunes 鳥取砂丘, Tottori': 'Tottori-shi',
    '61. Misasa Onsen 三朝温泉周辺, Tottori': 'Misasa-cho',
    '62. Akiyoshidai Karst 秋吉台, Yamaguchi': 'Mine-shi',
    '63. Shikoku Karst 四国カルスト, Ehime': 'Kumakogen-cho',
    '64. Ashizuri Cape 足摺岬, Kochi': 'Tosashimizu-shi',
    '65. Sata Cape 佐多岬, Kagoshima': 'Minamiosumi-cho',
    '66. Aso Kusasenri 草千里ヶ浜, Kumamoto': 'Aso-shi',
    '67. Daikanbo 大観峰, Kumamoto': 'Aso-shi',
    '68. Ikitsuki Island 生月島, Nagasaki': 'Hirado-shi',
    '69. Yobuko Cape Hado 波戸岬, Saga': 'Karatsu-shi',
    '70. Amaterasu Railway 高千穂, Miyazaki': 'Takachiho-cho',
    '71. Cape Toi 都井岬, Miyazaki': 'Kushima-shi',
    '72. Kaimondake 開聞岳周辺, Kagoshima': 'Ibusuki-shi',
    '73. Yoron Island 百合ヶ浜, Kagoshima': 'Yoron-cho',
    '74. Ishigaki Hirakubozaki 平久保崎, Okinawa': 'Ishigaki-shi',
    '75. Tamatorizaki Observatory 玉取崎展望台, Okinawa': 'Ishigaki-shi',
    '76. Iriomote Hoshizuna Beach 星砂の浜, Okinawa': 'Taketomi-cho',
    '77. Hateruma Observatory 波照間島, Okinawa': 'Taketomi-cho',
    '78. Cape Zanpa 残波岬, Okinawa': 'Yomitan-son',
    '79. Kouri Bridge 古宇利大橋, Okinawa': 'Nakijin-son',
    '80. Cape Hedo 辺戸岬, Okinawa': 'Kunigami-son',
    '81. Miyakojima Higashi-Hennazaki 東平安名崎, Okinawa': 'Miyakojima-shi',
    '82. Kurima Bridge 来間大橋, Okinawa': 'Miyakojima-shi',
    '83. Aogashima Observatory 青ヶ島展望公園, Tokyo': 'Aogashima-mura',
    '84. Niijima Habushiura 羽伏浦海岸, Tokyo': 'Niijima-mura',
    '85. Shikinejima Tomari Beach 泊海岸, Tokyo': 'Niijima-mura',
    '86. Ogasawara Weather Station 小笠原, Tokyo': 'Ogasawara-mura',
    '87. Kirigamine Highlands 霧ヶ峰, Nagano': 'Suwa-shi',
    '88. Shirakoma Pond 白駒池, Nagano': 'Sakuho-machi',
    '89. Yachiho Plateau 八千穂高原, Nagano': 'Sakuho-machi',
    '90. Senjojiki Cirque 千畳敷カール, Nagano': 'Komagane-shi',
    '91. Happo Pond 八方池, Nagano': 'Hakuba-mura',
    '92. Tsugaike Nature Park 栂池自然園, Nagano': 'Otari-mura',
    '93. Hakuba Iwatake 白馬岩岳, Nagano': 'Hakuba-mura',
    '94. Shiga Highlands 志賀高原, Nagano': 'Yamanouchi-machi',
    '95. Mt. Myoko 妙高高原, Niigata': 'Myoko-shi',
    '96. Yahiko Skyline 弥彦山, Niigata': 'Yahiko-mura',
    '97. Senami Coast 瀬波海岸, Niigata': 'Murakami-shi',
    '98. Gassan Hachigome 月山八合目, Yamagata': 'Tsuruoka-shi',
    '99. Toriumi Observatory 鳥海山鉾立, Akita': 'Yurihonjo-shi',
    '100. Cape Tappi 龍飛崎, Aomori': 'Sotogahama-machi',
    '101. Cape Notoro 能取岬, Hokkaido': 'Abashiri-shi',
    '102. Lake Mashu 摩周湖, Hokkaido': 'Teshikaga-cho',
    '103. Bihoro Pass 美幌峠, Hokkaido': 'Bihoro-cho',
    '104. Lake Kussharo 屈斜路湖, Hokkaido': 'Teshikaga-cho',
    '105. Cape Kiritappu 霧多布岬, Hokkaido': 'Hamanaka-cho',
    '106. Cape Erimo 襟裳岬, Hokkaido': 'Erimo-cho',
    '107. Notsuke Peninsula 野付半島, Hokkaido': 'Betsukai-cho',
    '108. Lake Saroma サロマ湖, Hokkaido': 'Saroma-cho',
    '109. Shiretoko Pass 知床峠, Hokkaido': 'Rausu-cho',
    '110. Cape Kamui 神威岬, Hokkaido': 'Shakotan-cho',
    '111. Omazaki 大間崎, Aomori': 'Oma-machi',
    '112. Hotokegaura 仏ヶ浦, Aomori': 'Sai-mura',
    '113. Lake Towada 十和田湖, Aomori': 'Towada-shi',
    '114. Hakkoda 八甲田山, Aomori': 'Aomori-shi',
    '115. Nyuto Onsen 乳頭温泉郷, Akita': 'Senboku-shi',
    '116. Tazawako 田沢湖, Akita': 'Senboku-shi',
    '117. Oga Nyudozaki 入道崎, Akita': 'Oga-shi',
    '118. Jodogahama 浄土ヶ浜, Iwate': 'Miyako-shi',
    '119. Kitayamazaki 北山崎, Iwate': 'Tanohata-mura',
    '120. Ryusendo 龍泉洞周辺, Iwate': 'Iwaizumi-cho',
    '121. Naruko Gorge 鳴子峡, Miyagi': 'Osaki-shi',
    '122. Izunuma 伊豆沼, Miyagi': 'Tome-shi',
    '123. Mt. Haguro 羽黒山, Yamagata': 'Tsuruoka-shi',
    '124. Funagata-yama 船形山展望台, Miyagi': 'Kami-machi',
    '125. Tadami Bridge 只見線第一橋梁, Fukushima': 'Mishima-machi',
    '126. Goshikinuma 五色沼, Fukushima': 'Kitashiobara-mura',
    '127. Inawashiro Lake 猪苗代湖, Fukushima': 'Inawashiro-machi',
    '128. Amaharashi Coast 雨晴海岸, Toyama': 'Takaoka-shi',
    '129. Tateyama Murodo 室堂, Toyama': 'Tateyama-machi',
    '130. Shogawa Gorge 庄川峡, Toyama': 'Nanto-shi',
    '131. Mitsukejima 見附島, Ishikawa': 'Suzu-shi',
    '132. Senmaida 白米千枚田, Ishikawa': 'Wajima-shi',
    '133. Rokkozaki 禄剛崎, Ishikawa': 'Suzu-shi',
    '134. Hakusan Chokaisanso 白山チブリ尾根避難小屋, Ishikawa': 'Hakusan-shi',
    '135. Ena Ravine Bridge 恵那峡大橋展望台, Gifu': 'Ena-shi',
    '136. Daibo Pass 大望峠, Nagano': 'Omachi-shi',
    '137. Norikura Kogen 乗鞍高原, Nagano': 'Matsumoto-shi',
    '138. Shirouma Oike 白馬大池, Nagano': 'Otari-mura',
    '139. Nojimazaki 野島崎, Chiba': 'Minamiboso-shi',
    '140. Kobentenjima 小弁天島, Chiba': 'Kamogawa-shi',
    '141. Izumo Hinomisaki 日御碕, Shimane': 'Izumo-shi',
    '142. Lake Shinji 宍道湖, Shimane': 'Matsue-shi',
    '143. Hashiguiiwa 橋杭岩, Wakayama': 'Kushimoto-cho',
    '144. Takeda Castle 竹田城跡, Hyogo': 'Asago-shi',
    '145. Ine Funaya 伊根の舟屋, Kyoto': 'Ine-cho',
    '146. Nima Sand Museum 仁摩サンドミュージアム, Shimane': 'Oda-shi',
    '147. Shionomisaki Cape 潮岬, Wakayama': 'Kushimoto-cho',
    '148. Nariai-ji Temple 成相寺展望台, Kyoto': 'Miyazu-shi',
    '149. Kumihama Bay 久美浜湾, Kyoto': 'Kyotango-shi',
    '150. Kashiwajima 柏島, Kochi': 'Otsuki-cho',
    '151. Tsunoshima Bridge 角島大橋, Yamaguchi': 'Shimonoseki-shi',
    '152. Motonosumi Shrine 元乃隅神社, Yamaguchi': 'Nagato-shi',
    '153. Chichibugahama 父母ヶ浜, Kagawa': 'Mitoyo-shi',
    '154. Cape Muroto 室戸岬, Kochi': 'Muroto-shi',
    '155. Ouchi-juku 大内宿, Fukushima': 'Shimogo-machi',
    '156. Hoshitoge Rice Terraces 星峠の棚田, Niigata': 'Tokamachi-shi',
    '157. Lake Hibara 桧原湖, Fukushima': 'Kitashiobara-mura',
    '158. Cape Shiriya 尻屋崎, Aomori': 'Higashidori-mura',
    '159. Lake Ogawara 小川原湖, Aomori': 'Misawa-shi',
    '160. Cape Nosappu 納沙布岬, Hokkaido': 'Nemuro-shi',
    '161. Cape Chikyu 地球岬, Hokkaido': 'Muroran-shi',
    '162. Lake Onneto オンネトー, Hokkaido': 'Ashoro-cho',
    '163. Shirogane Blue Pond 青い池, Hokkaido': 'Biei-cho',
    '164. Cape Esan 恵山岬, Hokkaido': 'Hakodate-shi',
    '165. Koganezaki 黄金崎, Shizuoka': 'Izu-shi',
    '166. Gokayama Ainokura 五箇山相倉集落, Toyama': 'Nanto-shi',
    '167. Mikuni Pass 三国峠, Hokkaido': 'Kamishihoro-cho',
    '168. Oirase Stream 奥入瀬渓流, Aomori': 'Towada-shi',
    '169. Tanesashi Coast 種差海岸, Aomori': 'Hachinohe-shi',
    '170. Kabushima Shrine 蕪島神社, Aomori': 'Hachinohe-shi',
    '171. Genbikei Gorge 厳美渓, Iwate': 'Ichinoseki-shi',
    '172. Mt. Kurikoma 栗駒山, Miyagi': 'Kurihara-shi',
    '173. Tengendai 天元台高原, Yamagata': 'Yonezawa-shi',
    '174. Bandai-san 磐梯山, Fukushima': 'Kitashiobara-mura',
    '175. Akan International Crane 釧路湿原, Hokkaido': 'Kushiro-cho',
    '176. Lake Akan 阿寒湖, Hokkaido': 'Kushiro-shi',
    '177. Cape Ochiishi 落石岬, Hokkaido': 'Nemuro-shi',
    '178. Lake Toya 洞爺湖, Hokkaido': 'Toyako-cho',
    '179. Noboribetsu Jigokudani 登別地獄谷, Hokkaido': 'Noboribetsu-shi',
    '180. Muroto Geopark 室戸ジオパーク, Kochi': 'Muroto-shi',
    '181. Sadamisaki Peninsula 佐田岬, Ehime': 'Ikata-cho',
    '182. Mt. Ishizuchi 石鎚山, Ehime': 'Saijo-shi',
    '183. Iya Valley 祖谷のかずら橋, Tokushima': 'Miyoshi-shi',
    '184. Naruto Whirlpools 鳴門海峡, Tokushima': 'Naruto-shi',
    '185. Mt. Tsurugi 剣山, Tokushima': 'Miyoshi-shi',
    '186. Sandankyo Gorge 三段峡, Hiroshima': 'Akiota-cho',
    '187. Tomonoura 鞆の浦, Hiroshima': 'Fukuyama-shi',
    '188. Sandanbeki 三段壁, Wakayama': 'Shirahama-cho',
    '189. Nachi Falls 那智の滝, Wakayama': 'Nachikatsuura-cho',
    '190. Koyasan 高野山奥之院, Wakayama': 'Koya-cho',
    '191. Amanohashidate 天橋立, Kyoto': 'Miyazu-shi',
    '192. Kinosaki Onsen 城崎温泉, Hyogo': 'Toyooka-shi',
    '193. Hyonosen Ridge 氷ノ山, Hyogo': 'Yabu-shi',
    '194. Shodoshima Olive Park 小豆島, Kagawa': 'Shodoshima-cho',
    '195. Tsurugi Highlands 剣山スーパー林道, Tokushima': 'Tsurugi-cho',
    '196. Higashi-Aka Island 渡嘉敷島東阿嘉, Okinawa': 'Tokashiki-son',
    '197. Shimanto River 四万十川, Kochi': 'Shimanto-shi',
    '198. Cape Soya 宗谷岬, Hokkaido': 'Wakkanai-shi',
    '199. Kunimigaoka 国見ヶ丘, Miyazaki': 'Takachiho-cho',
    '200. Kirishima Shrine 霧島神宮, Kagoshima': 'Kirishima-shi',
    '201. Yakushima Shiratani 屋久島, Kagoshima': 'Yakushima-cho',
    '202. Amami Oshima 奄美大島, Kagoshima': 'Amami-shi',
    '203. Yonaguni Island 与那国島, Okinawa': 'Yonaguni-cho',
    '204. Iriomote Jungle カヌーツアー, Okinawa': 'Taketomi-cho',
    '205. Okunoshima Rabbit 大久野島, Hiroshima': 'Takehara-shi',
    '206. Mitani Valley 三谷峡, Okayama': 'Kibichuo-cho',
    '207. Uradome Coast 浦富海岸, Tottori': 'Iwami-cho',
    '208. Izumo Taisha 出雲大社, Shimane': 'Izumo-shi',
    '209. Nita Pass 仁多峠, Shimane': 'Okuizumo-cho',
    '210. Oki Islands 隠岐の島, Shimane': 'Okinoshima-cho',
    '211. Dogo Islands 隠岐・島後, Shimane': 'Okinoshima-cho',
    '212. Ise Jingu 伊勢神宮, Mie': 'Ise-shi',
    '213. Observation Tower ガーデンタワー, Yamanashi': 'Fujikawaguchiko-machi',
    '214. Gujo Hachiman 郡上八幡, Gifu': 'Gujo-shi',
    '215. Magome-juku 馬籠宿, Gifu': 'Nakatsugawa-shi',
    '216. Bessan Plateau 別山高原, Ishikawa': 'Hakusan-shi',
    '217. Eiheiji Temple 永平寺, Fukui': 'Eiheiji-cho',
    '218. Tojinbo 東尋坊, Fukui': 'Sakai-shi',
    '219. Lake Biwa Biwako Terrace 琵琶湖, Shiga': 'Otsu-shi',
    '220. Mt. Ibuki Summit 伊吹山頂, Shiga': 'Maibara-shi',
    '221. Gozaisho Summit 御在所岳, Mie': 'Komono-cho',
    '222. Iide Mountains 飯豊連峰, Yamagata': 'Iide-machi',
    '223. Karasawa Cirque 涸沢カール, Nagano': 'Matsumoto-shi',
    '224. Dorokyo Gorge 瀞峡, Wakayama': 'Kumano-shi',
    '225. Awaji Southern Cape 淡路島南端, Hyogo': 'Minamiawaji-shi',
    '226. Tottori Daisen 大山, Tottori': 'Daisen-cho',
    '227. Tsuno Plateau 津野山高原, Kochi': 'Tsuno-cho',
    '228. Kawakami Village 川上村星空, Nara': 'Kawakami-mura',
    '229. Miyajima 厳島神社, Hiroshima': 'Hatsukaichi-shi',
    '230. Kintaikyo Bridge 錦帯橋, Yamaguchi': 'Iwakuni-shi',
    '231. Kotohira-gu 金刀比羅宮, Kagawa': 'Kotohira-cho',
    '232. Oboke Gorge 大歩危峡, Tokushima': 'Miyoshi-shi',
    '233. Daisetsuzan Asahidake 大雪山旭岳, Hokkaido': 'Higashikawa-cho',
    '234. Katsurahama Beach 桂浜, Kochi': 'Kochi-shi',
    '235. Hinokage Starfield 日之影星空, Miyazaki': 'Hinokage-cho',
    '236. Sefuri Summit 脊振山頂, Fukuoka': 'Fukuoka-shi',
    '237. Sefuri Highlands 脊振山系, Saga': 'Saga-shi',
    '238. Tara Highland 多良岳, Saga': 'Tara-cho',
    '239. Unzen Nita Pass 雲仙仁田峠, Nagasaki': 'Unzen-shi',
    '240. Kuju Highlands 久住高原, Oita': 'Taketa-shi',
    '241. Ichifusa Highland 一房高原, Kumamoto': 'Mizukami-mura',
    '242. Usuki Stone Buddhas 臼杵石仏, Oita': 'Usuki-shi',
    '243. Sakurajima East Coast 桜島有村溶岩展望所, Kagoshima': 'Kagoshima-shi',
    '244. Yanbaru Forest 与那覇岳, Okinawa': 'Kunigami-son',
    '245. Sefa-utaki 斎場御嶽, Okinawa': 'Nanjo-shi',
    '246. Cape Manzamo 万座毛, Okinawa': 'Onna-son',
    '247. Aguni Island 粟国島, Okinawa': 'Aguni-son',
    '248. Kume Island 久米島, Okinawa': 'Kumejima-cho',
    '249. Zakimi Castle 座喜味城跡, Okinawa': 'Yomitan-son',
    '250. Cape Maeda 真栄田岬, Okinawa': 'Onna-son',
    '251. Isumi Railway Crossing いすみ鉄道第二五之町踏切, Chiba': 'Isumi-shi',
    '252. Oyama Senmaida 大山千枚田, Chiba': 'Kamogawa-shi',
    '253. Tonami no Torii 東浪見の鳥居, Chiba': 'Ichinomiya-machi',
    '254. Asahi Funakawa あさひ舟川「春の四重奏」, Toyama': 'Asahi-machi',
    '255. Mawaki Ruins 真脇遺跡, Ishikawa': 'Noto-cho',
    '256. Hoshi no Kanrankan 星の観察館, Ishikawa': 'Hakusan-shi',
    '257. Hakusan Tenbodai 白山展望台, Ishikawa': 'Hakusan-shi',
    '258. Shikanotsuno Observatory 鹿角平天文台, Fukushima': 'Tanagura-machi',
    '259. Koriyama Nunobiki Wind Farm 郡山布引風の高原, Fukushima': 'Koriyama-shi',
    '260. Bandaisan Viewpoint 磐梯山眺望箇所, Fukushima': 'Kitashiobara-mura',
    '261. Kaneyama Fureai Square かねやまふれあい広場, Fukushima': 'Kaneyama-machi',
    '262. Ueno Sky Bridge 上野スカイブリッジ, Gunma': 'Ueno-mura',
    '263. Kurabuchi Children くらぶちこども天文台, Gunma': 'Takasaki-shi',
    '264. Kozumaki Ranch Observatory 神津牧場天文台, Gunma': 'Shimonita-machi',
    '265. Takane Observatory 高根展望台, Gunma': 'Numata-shi',
    '266. Okutadami Dam 奥只見ダム, Niigata': 'Uonuma-shi',
    '267. Oshima Mihara-yama 三原山頂上, Tokyo': 'Oshima-machi',
    '268. Oshima Habu Port 波浮港, Tokyo': 'Oshima-machi',
    '269. Minami-Daito Island 南大東島, Okinawa': 'Minamidaito-son',
}


st.set_page_config(page_title="Astro Map Pro", page_icon="🌌", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .block-container { padding-top: 0.8rem; padding-bottom: 0.8rem; padding-left: 2rem; padding-right: 2rem; }
    iframe { width: 100% !important; }
    .stTable table { width: 100% !important; margin-bottom: 0px !important; }
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', 'Segoe UI', 'Hiragino Sans', 'Yu Gothic', sans-serif; }
    [data-testid="stMainBlockContainer"] { padding-top: 0.8rem !important; }
    .metric-card {
        background: linear-gradient(145deg, rgba(30,41,59,.96), rgba(15,23,42,.96));
        padding: 15px;
        border-radius: 14px;
        border: 1px solid rgba(148,163,184,.18);
        margin-bottom: 12px;
        box-shadow: 0 8px 24px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.06);
        position: relative; overflow: hidden;
        transition: border-color .25s ease, box-shadow .25s ease;
    }
    .metric-card::before {
        content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
        background: linear-gradient(90deg, transparent, #38bdf8 35%, #a78bfa 65%, transparent); opacity: .75;
    }
    .metric-card::after {
        content: ""; position: absolute; top: -40px; right: -40px; width: 120px; height: 120px;
        background: radial-gradient(circle, rgba(56,189,248,.14), transparent 70%);
        pointer-events: none;
    }
    .metric-card:hover { border-color: rgba(56,189,248,.50);
        box-shadow: 0 8px 24px rgba(0,0,0,.35), 0 0 22px rgba(56,189,248,.14), inset 0 1px 0 rgba(255,255,255,.06); }
    * { scrollbar-width: thin; scrollbar-color: #475569 transparent; }
    .wx-card {
        background: linear-gradient(180deg, #1f0e03, #140800);
        border: 1px solid rgba(251,146,60,.38);
        border-radius: 16px; overflow: hidden; margin-bottom: 8px;
        box-shadow: 0 10px 30px rgba(0,0,0,.45), 0 0 24px rgba(234,88,12,.12), inset 0 1px 0 rgba(255,255,255,.06);
    }
    .wx-card table.wx-table {
        width: 100%; table-layout: fixed; border-collapse: collapse;
        margin: 0 !important; border: none !important; font-size: 14px;
        font-variant-numeric: tabular-nums;
    }
    .wx-card .wx-table th, .wx-card .wx-table td {
        border: none !important;
        border-bottom: 1px solid rgba(251,146,60,.14) !important;
    }
    .wx-card .wx-table tbody tr:last-child td { border-bottom: none !important; }
    .wx-card .wx-table tbody tr { transition: background .15s ease; }
    .wx-card .wx-table tbody tr:hover { background: rgba(251,146,60,.18) !important; }
    /* ── Điện thoại: thu gọn padding/cỡ chữ để 5 cột (nhất là 4 sao) vừa khít, sao không sát mép phải ── */
    @media (max-width: 520px) {
        .wx-card table.wx-table { font-size: 12.5px; }
        .wx-card .wx-table th, .wx-card .wx-table td { padding-left: 4px !important; padding-right: 4px !important; }
        .wx-card .wx-table th:first-child, .wx-card .wx-table td:first-child { padding-left: 8px !important; }
        .wx-card .wx-table .wx-ci { font-size: 16px !important; }
        .wx-card .wx-table .wx-cp { font-size: 13px !important; margin-left: 1px !important; }
        .wx-card .wx-table .wx-th { font-size: 12px !important; }
        .wx-card .wx-table .wx-stars { font-size: 17px !important; padding-right: 8px !important; }
        .wx-card .wx-table .wx-stars span { margin-right: 1px !important; }
    }
    /* Chữ gợi ý chatbox: nhỏ hơn trên điện thoại để không xuống dòng */
    div[data-testid="stChatInput"] textarea::placeholder { font-size: 12px !important; }
    @media (max-width: 520px) {
        div[data-testid="stChatInput"] textarea::placeholder { font-size: clamp(8.5px, 2.45vw, 10.5px) !important; letter-spacing: -0.1px; }
    }
    .source-card {
        background-color: #1e293b;
        border-radius: 10px;
        border: 1px solid #334155;
        margin-bottom: 12px;
        padding: 10px 15px 4px 15px;
    }
    .geo-highlight {
        font-family: 'Courier New', monospace;
        font-size: 19px;
        font-weight: bold;
        line-height: 1.6;
        margin-top: 5px;
    }
    .zenith-subtext {
        font-family: 'Courier New', monospace;
        font-size: 12px;
        color: #94a3b8;
        margin-top: 8px;
        border-top: 1px solid #475569;
        padding-top: 6px;
    }
    .footer-copyright {
        text-align: center; color: #64748b; font-size: 13px;
        font-weight: 500; margin-top: 30px; padding-top: 15px;
        border-top: 1px solid #334155;
    }
    /* Shrink gap between source label div and the selectbox below it */
    .source-card + div { margin-top: -10px !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* ── Nối 7 tab ngày + bảng kết quả thành 1 khối ── */
div.st-key-nav_box[data-testid="stVerticalBlock"] {
    background: linear-gradient(180deg, rgba(60,26,8,.85), rgba(40,18,6,.78)) !important;
    border: 1px solid rgba(251,146,60,.45) !important; border-bottom: 1px solid rgba(251,146,60,.20) !important;
    border-radius: 16px 16px 0 0 !important; padding: 8px 8px 0 8px !important; margin-bottom: 0 !important;
}
[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] .wx-card) { margin-top: -16px !important; }
.wx-card { border-top: none !important; border-radius: 0 0 16px 16px !important; }
/* ── Icon / số liệu trong bảng: căn giữa ô ── */
.wx-card .wx-table th, .wx-card .wx-table td { text-align: center !important; }
.wx-card .wx-table td > div[style*="display:flex"] { justify-content: center !important; }

/* ── Map: desktop 600px, điện thoại 520px ── */
:root { --ms: -25px; }   /* desktop: map 600px (575 - (-25)) */
iframe[title="streamlit_folium.st_folium"] { height: calc(575px - var(--ms)) !important; }
@media (max-width: 600px) {
    :root { --ms: 55px; }
}
[data-testid="stElementContainer"]:has(iframe[title="streamlit_folium.st_folium"]) { position: relative; }
body.astro-menu-open [data-testid="stElementContainer"]:has(iframe[title="streamlit_folium.st_folium"]) { z-index: 10001; }
div[data-testid="stDialog"] > div { background: #0f172a !important; color: #e2e8f0 !important; border: 1px solid rgba(255,255,255,.14); }
div[data-testid="stDialog"] [role="dialog"] h2, div[data-testid="stDialog"] [role="dialog"] button svg { color: #f1f5f9 !important; fill: #f1f5f9; }
div[data-testid="stDialog"] [role="dialog"] [data-testid="stCaptionContainer"] { color: #94a3b8 !important; }
div[data-testid="stDialog"] [role="dialog"] button[kind="secondary"] { background: rgba(255,255,255,.06) !important; color: #e2e8f0 !important; border: 1px solid rgba(255,255,255,.18) !important; }
div[data-testid="stDialog"] [role="dialog"] { width: 330px !important; max-width: 94vw !important; }
div[data-testid="stDialog"] > div { width: 330px !important; max-width: 94vw !important; background: rgba(14,22,40,.80) !important; -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); border-radius: 18px; }
div[data-testid="stDialog"] [role="dialog"] button[kind="secondary"] { background: rgba(251,191,36,.18) !important; color: #fcd34d !important; border: 1px solid rgba(251,191,36,.35) !important; min-height: 28px !important; padding: 0 !important; }
div[data-testid="stDialog"] [role="dialog"] button[kind="secondary"] p { font-size: 12px !important; }
div[data-testid="stDialog"] [role="dialog"] h2 { display: none !important; }
div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] { margin-top: 14px; padding-right: 26px; flex-wrap: nowrap !important; gap: 6px !important; align-items: center; }
div[data-testid="stDialog"] [data-testid="stColumn"] { min-width: 0 !important; }
.ai-sum { transform: translateY(-100%) scale(0.6667); max-width: calc((100% - 12px) * 1.5); }
@media (min-width:768px) and (pointer:fine) { .ai-sum { transform: translateY(-100%) scale(0.85); max-width: calc((100% - 12px) * 1.17); } }
[class*="st-key-sel_source_"] { margin-top: -14px !important; margin-bottom: -6px !important; width: 100% !important; }
.st-key-cam_slot { margin-top: -12px; position: relative; }
.st-key-cam_toggle { position: absolute !important; top: 8px; right: 8px; z-index: 5; width: auto !important; margin: 0 !important; }
.st-key-cam_toggle button { min-height: 0 !important; height: 22px !important; width: 26px !important; padding: 0 !important; border-radius: 8px !important; background: rgba(15,23,42,.35) !important; border: 1px solid rgba(255,255,255,.28) !important; -webkit-backdrop-filter: blur(4px); backdrop-filter: blur(4px); }
.st-key-cam_toggle button p { font-size: 10px !important; line-height: 1 !important; color: #e2e8f0 !important; }
[class*="st-key-sel_source_"] [data-baseweb="select"] > div { min-height: 24px !important; height: 26px !important; background: rgba(255,255,255,.07) !important; color: #e2e8f0 !important; border: 1px solid rgba(255,255,255,.16) !important; border-radius: 10px !important; font-size: 11px !important; line-height: 1.1 !important; padding-top: 0 !important; padding-bottom: 0 !important; }
.stTabs [data-baseweb="tab"] { color: #94a3b8 !important; height: 30px; padding: 0 10px; font-size: 13px; }
.stTabs [data-baseweb="tab"][aria-selected="true"] { color: #6ee7b7 !important; }
.stTabs [data-baseweb="tab-highlight"] { background: #34d399 !important; }
.stTabs [data-baseweb="tab-list"] { gap: 2px; }
[role="tab"], [role="tab"] * { color: #94a3b8 !important; }
[role="tab"][aria-selected="true"], [role="tab"][aria-selected="true"] * { color: #6ee7b7 !important; }
[role="tab"] { height: 30px; padding: 0 10px; }
button[role="tab"][aria-selected="true"] { color: #6ee7b7 !important; }
button[role="tab"][aria-selected="true"] p { color: #6ee7b7 !important; }
[role="tablist"] [class*="highlight"], [role="tablist"] + div[class*="highlight"] { background: #34d399 !important; }
.stTabs [data-baseweb="tab-panel"] { padding-top: 6px; }
[class*="st-key-sel_source_"] [data-testid="stSelectbox"], [class*="st-key-sel_source_"] .react-aria-ComboBox { min-height: 0 !important; }
[class*="st-key-sel_source_"] .react-aria-ComboBox > div { height: 26px !important; min-height: 0 !important; background: rgba(255,255,255,.07) !important; border: 1px solid rgba(255,255,255,.16) !important; border-radius: 10px !important; }
[class*="st-key-sel_source_"] .react-aria-ComboBox input { height: 24px !important; min-height: 0 !important; font-size: 11px !important; color: #e2e8f0 !important; padding-top: 0 !important; padding-bottom: 0 !important; }
[class*="st-key-sel_source_"] .react-aria-ComboBox button { height: 24px !important; min-height: 0 !important; }
.st-key-moon_wrap { position: relative; }
.st-key-moon_wrap [data-testid="stElementContainer"]:has(button) { position: absolute !important; top: 4px; left: 4px; width: 128px !important; height: 28px; margin: 0 !important; z-index: 3; }
.st-key-moon_wrap [data-testid="stElementContainer"]:has(button) [data-testid="stButton"] { height: 100%; }
.st-key-moon_wrap [data-testid="stElementContainer"]:has(button) button { width: 100% !important; height: 100% !important; min-height: 0 !important; opacity: 0; cursor: pointer; }
/* ảnh st.image (GPV…): bỏ nút phóng to toàn màn hình ở góc trên phải */
[data-testid="stElementToolbar"], [data-testid="StyledFullScreenButton"], button[title="View fullscreen"] { display: none !important; }
/* ── Mọi màn hình (desktop + điện thoại): bớt khoảng trống ── */
[data-testid="stMainBlockContainer"] { padding-top: 8px !important; }
    /* khối chỉ chứa <style> (cao 0) vẫn chiếm 1 khoảng gap → triệt phần gap, chỉ với các khối nằm TRƯỚC map */
    [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style:only-child):has(~ [data-testid="stElementContainer"] iframe[title="streamlit_folium.st_folium"]) { margin-bottom: -16px !important; }
    [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > div[style*="38px"]:only-child):has(~ [data-testid="stElementContainer"] iframe[title="streamlit_folium.st_folium"]) { display: none !important; }
    [data-testid="stLayoutWrapper"]:has(> .st-key-astro_ai_panel) { margin-bottom: -18px !important; }
    [data-testid="stLayoutWrapper"]:has(> .st-key-nav_box) { margin-top: -51px !important; }
    [data-testid="stLayoutWrapper"]:has(> .stHorizontalBlock) ~ * { margin-top: -8px !important; }
    [data-testid="stElementContainer"]:has(> iframe[height="272"]), [data-testid="stElementContainer"]:has(iframe[height="272"]) { margin-bottom: -26px !important; }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] { font-size: 11px !important; height: 22px !important; max-width: 100% !important; }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] span { font-size: 11px !important; }
    [data-testid="stMultiSelect"] input, [data-testid="stMultiSelect"] [data-baseweb="select"] { font-size: 12px !important; }
    [data-testid="stMarkdown"] hr { margin: 0 !important; }
    [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] hr) { margin-top: 0 !important; margin-bottom: -6px !important; }
    [data-testid="stMarkdown"] h3 { padding: 6px 0 8px !important; margin: 0 !important; }
</style>
""", unsafe_allow_html=True)

UI_AURORA = True   # False = quay về giao diện phẳng như cũ

if UI_AURORA:
    st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(1100px 560px at 8% -8%,  rgba(56,189,248,.16), transparent 60%),
        radial-gradient(900px 520px at 96% 2%,   rgba(167,139,250,.16), transparent 60%),
        radial-gradient(900px 520px at 50% 112%, rgba(52,211,153,.09),  transparent 60%),
        #060a14 !important;
    background-attachment: fixed !important;
}
.metric-card {
    background: linear-gradient(145deg, rgba(30,41,59,.28), rgba(15,23,42,.16)) !important;
    -webkit-backdrop-filter: blur(18px) saturate(160%); backdrop-filter: blur(18px) saturate(160%);
    border: 1px solid rgba(255,255,255,.09) !important;
    box-shadow: 0 10px 32px rgba(0,0,0,.40), inset 0 1px 0 rgba(255,255,255,.10) !important;
}
.wx-card {
    background: linear-gradient(180deg, rgba(60,26,8,.36), rgba(24,10,3,.46)) !important;
    -webkit-backdrop-filter: blur(18px) saturate(150%); backdrop-filter: blur(18px) saturate(150%);
    border: 1px solid rgba(251,146,60,.45) !important;
    box-shadow: 0 12px 36px rgba(0,0,0,.50), 0 0 34px rgba(251,146,60,.16), inset 0 1px 0 rgba(255,255,255,.08) !important;
}
.wx-card { background: rgba(16,185,129,.10) !important; border: 1px solid rgba(167,243,208,.30) !important; border-radius: 0 0 20px 20px !important;
    -webkit-backdrop-filter: blur(22px) saturate(180%); backdrop-filter: blur(22px) saturate(180%);
    box-shadow: 0 8px 30px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.18) !important;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Inter, system-ui, sans-serif; }
.wx-card .wx-table thead tr { background: rgba(16,185,129,.20) !important; }
.wx-card .wx-table th { color: #d1fae5 !important; font-weight: 600 !important; letter-spacing: .02em; }
.wx-card .wx-table tbody tr { background: transparent !important; }
.wx-card .wx-table tbody tr:nth-child(even) { background: rgba(255,255,255,.04) !important; }
.wx-card .wx-table tbody tr:hover { background: rgba(110,231,183,.14) !important; }
.wx-card .wx-table th, .wx-card .wx-table td { border-bottom: 1px solid rgba(209,250,229,.12) !important; }
.wx-card .wx-table td { color: #ecfdf5 !important; font-weight: 500; }
.wx-card .wx-table td.wx-th { color: #ecfdf5 !important; }
.stMarkdown h3 { letter-spacing: .02em; text-shadow: 0 0 22px rgba(56,189,248,.25); }
hr { border-color: rgba(148,163,184,.18) !important; }
div[data-testid="stChatInput"] > div {
    background: rgba(15,23,42,.62) !important;
    -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
}
div[class*="st-key-astro_ai_answer_box"] {
    background: rgba(15,23,42,.55) !important;
    -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,.09) !important; border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ────────────────────────────────────────────────────────────
for k, v in [("lat", 35.6895), ("lon", 139.6917),
             ("map_center", [35.6895, 139.6917]), ("zoom", 7),
             ("day_offset", 0), ("location_name", "Tokyo, Japan"),
             ("is_custom_point", True), ("weather_source", "🔀 Blend (JMA&ECMWF)"), ("star_mode", "both"),
             ("active_source_used", "JMA"),
             ("_last_tip", None), ("_last_lc", None),
             ("_source_auto", True), ("_ecmwf_available", True),
             ("map_tile", "himawari"),
             ("_need_fly", False), ("_skip_prefetch", False),
             ("_scan_result", None), ("_scan_days", 0), ("_scan_scanning", False), ("_scan_region", "kanto"), ("_scan_best", False),
             ("_scan_tonight", False), ("_scan_fallback_label", None),
             ("_ai_rings", []), ("_ai_panel", [])]:
    if k not in st.session_state:
        st.session_state[k] = v

# Nippon Kishou chỉ có 3 đêm đầu: từ đêm thứ 4 tự chuyển sang JMA&ECMWF (model);
# quay lại 3 đêm đầu thì tự chuyển về NK+JMA&ECMWF (both). User chọn tay → không tự đổi nữa.
if st.session_state.day_offset >= 3:
    if st.session_state.star_mode in ("nk", "both"):
        st.session_state.star_mode = "model"
        st.session_state["_nk_pref"] = True
elif st.session_state.get("_nk_pref"):
    st.session_state.star_mode = "both"
    st.session_state["_nk_pref"] = None

# ── HELPERS ──────────────────────────────────────────────────────────────────
def _strip_loc_num(name: str) -> str:
    """Bỏ số thứ tự ở đầu tên địa danh: '15. Kamikochi...' → 'Kamikochi...'"""
    import re
    return re.sub(r'^\d+\.\s*', '', name).strip()

def _disp_name_html(name: str) -> str:
    """Tên hiển thị (đã bỏ chữ Nhật) tô màu cam, dùng trong tiêu đề."""
    import html as _h
    return f'<span style="color:#fb923c;">{_h.escape(_disp_name(name))}</span>'

def _disp_name(name: str) -> str:
    """Tên hiển thị gọn: bỏ số thứ tự đầu + chữ Nhật.
    'Senjojiki Cirque 千畳敷カール, Nagano' -> 'Senjojiki Cirque, Nagano'. Chỉ dùng để HIỂN THỊ."""
    import re
    n = re.sub(r'^\d+\.\s*', '', name or '')
    n = re.sub(r'[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]+', ' ', n)
    n = re.sub(r'\(\s*\)|（\s*）', '', n)
    n = re.sub(r'\s+,', ',', n)
    n = re.sub(r'\s+', ' ', n).strip(' ,')
    return n or re.sub(r'^\d+\.\s*', '', name or '').strip()

def _map_label_name(name: str) -> str:
    """Tên trên nhãn 📍 của map: chỉ chữ Latin. 'Enzan-so 燕山荘/イルカ岩, Nagano' -> 'Enzan-so, Nagano'."""
    n = _disp_name(name)
    return re.sub(r'[\s/・\-]+(?=,|$)', '', n) or n

@st.cache_data(ttl=3600, show_spinner=False)   # cache 1 giờ — tên địa điểm không đổi
def fetch_location_name(lat, lon):
    url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=10&addressdetails=1&accept-language=en"
    try:
        res = requests.get(url, headers={"User-Agent": "AstroMapPro/7.0"}, timeout=3)
        if res.status_code == 200:
            addr = res.json().get("address", {})
            city = addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county")
            state = addr.get("state")
            if city and state: return f"{city}, {state}"
            return state or city or "Unknown"
    except: pass
    return "Unknown Location"

_MOON_TZ_H = 9   # múi giờ địa phương của trang (JST); date_obj là NGÀY BẮT ĐẦU ĐÊM theo giờ địa phương

@functools.lru_cache(maxsize=512)
def _moon_state_cached(y, m, d):
    """(độ sáng %, pha 0..1) của Mặt Trăng tại GIỮA ĐÊM (00:00 giờ địa phương sáng hôm sau) — tính bằng thiên văn (ephem),
    không dùng công thức chu kỳ trung bình (sai tới ±5%, và bị lệch theo giờ mở trang)."""
    mid_local = datetime(y, m, d) + timedelta(days=1)
    utc = mid_local - timedelta(hours=_MOON_TZ_H)
    t = utc.strftime("%Y/%m/%d %H:%M:%S")
    mo = ephem.Moon(t)
    illum = round(float(mo.phase), 1)
    phase = (float(mo.elong) / (2 * math.pi)) % 1.0       # elong > 0: trăng tròn dần (sáng bên phải ở bán cầu bắc)
    return illum, phase

def _moon_state(date_obj):
    return _moon_state_cached(date_obj.year, date_obj.month, date_obj.day)

def get_moon_phase_percent(date_obj):
    """% phần sáng của Mặt Trăng của ĐÊM bắt đầu vào ngày date_obj (đo ở giữa đêm). Chỉ lấy phần NGÀY của date_obj."""
    illum, phase = _moon_state(date_obj)
    if phase < 0.03 or phase > 0.97: desc = "New Moon（新月）🌑"
    elif phase < 0.22: desc = "Waxing Crescent（月齢初期）"
    elif phase < 0.28: desc = "First Quarter（上弦の月）"
    elif phase < 0.47: desc = "Waxing Gibbous（月齢中期）"
    elif phase < 0.53: desc = "Full Moon（満月）🌕"
    elif phase < 0.72: desc = "Waning Gibbous（月齢後期）"
    elif phase < 0.78: desc = "Last Quarter（下弦の月）"
    else: desc = "Waning Crescent（月齢末期）"
    return illum, desc

def _moon_img_b64(date_obj, size=42, ring=False, halo=False):
    """Ảnh SVG (base64) của pha trăng: phần sáng tính đúng theo % hiển thị (cùng công thức với get_moon_phase_percent);
    sáng bên phải khi trăng đang tròn dần (bán cầu bắc), bên trái khi khuyết dần. Không viền; phần tối chỉ là đĩa rất mờ."""
    import base64 as _b64
    _il, phase = _moon_state(date_obj)
    k = _il / 100.0                                        # 0..1 phần được chiếu sáng (cùng nguồn với get_moon_phase_percent)
    rx = 48.0 * abs(1 - 2 * k)                              # bán trục ngắn của đường phân chia sáng/tối
    sweep = 0 if k < 0.5 else 1                             # lưỡi liềm: cong vào trong; gần tròn: cong ra ngoài
    tf = '' if phase < 0.5 else ' transform="translate(100,0) scale(-1,1)"'   # khuyết dần → phần sáng ở bên trái
    lit = (f'<clipPath id="c"><path{tf} d="M50 2 A48 48 0 0 1 50 98 A{rx:.2f} 48 0 0 {sweep} 50 2 Z"/></clipPath>'
           if k > 0.003 else '')
    maria = ('<ellipse cx="38" cy="31" rx="13" ry="10"/><ellipse cx="57" cy="30" rx="7" ry="6"/>'
             '<ellipse cx="62" cy="47" rx="11" ry="7"/><ellipse cx="81" cy="40" rx="5" ry="4"/>'
             '<ellipse cx="25" cy="50" rx="10" ry="17"/><ellipse cx="42" cy="67" rx="9" ry="6"/>'
             '<ellipse cx="74" cy="62" rx="7" ry="6"/><ellipse cx="50" cy="48" rx="6" ry="9" opacity=".6"/>')
    body = ('<g clip-path="url(#c)"><circle cx="50" cy="50" r="48" fill="url(#g)"/>'
            f'<g filter="url(#b)" fill="#8d8d88" opacity=".5">{maria}</g></g>') if lit else ''
    if halo:   # quầng sáng vàng: bán kính + độ đậm tỉ lệ với % phần sáng (trăng tròn = to nhất, trăng non = không có)
        _rh = 48.0 + 46.0 * k
        _op = min(0.85, 0.95 * k)
        _hal = (f'<radialGradient id="hl" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fde68a" stop-opacity="{_op:.3f}"/>'
                f'<stop offset="{48.0 / _rh:.3f}" stop-color="#fde68a" stop-opacity="{_op:.3f}"/>'
                f'<stop offset="1" stop-color="#fde68a" stop-opacity="0"/></radialGradient>') if k > 0.01 else ''
        _hal_c = f'<circle cx="50" cy="50" r="{_rh:.1f}" fill="url(#hl)"/>' if k > 0.01 else ''
        _vb, _sz = "-50 -50 200 200", size * 2
    else:
        _hal = _hal_c = ''
        _vb, _sz = "0 0 100 100", size
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_vb}" width="{_sz}" height="{_sz}">'
           '<defs><radialGradient id="g" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fbfbf6"/>'
           '<stop offset=".82" stop-color="#e6e6df"/><stop offset="1" stop-color="#b8b8b1"/></radialGradient>'
           '<filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.8"/></filter>'
           f'{lit}{_hal}</defs>{_hal_c}'
           + ('<circle cx="50" cy="50" r="48" fill="#1e293b"/>' if ring     # icon biểu đồ: nền đĩa TỐI → thấy cả khi trăng 0%
              else '<circle cx="50" cy="50" r="48" fill="#94a3b8" opacity=".10"/>')
           + body + '</svg>')
    return _b64.b64encode(svg.encode("utf-8")).decode("ascii")

def _moon_icon(desc):
    """Tên pha trăng (đầu chuỗi mô tả) → emoji pha trăng."""
    d = str(desc)
    for key, ic in (("New Moon", "🌑"), ("Waxing Crescent", "🌒"), ("First Quarter", "🌓"), ("Waxing Gibbous", "🌔"),
                    ("Full Moon", "🌕"), ("Waning Gibbous", "🌖"), ("Last Quarter", "🌗"), ("Waning Crescent", "🌘")):
        if d.startswith(key):
            return ic
    return "🌙"

# ── LỊCH TRĂNG (cửa sổ nhỏ mở từ khung MOON PHASE) ───────────────────────────────
import contextlib as _ctxlib
_moon_dlg_deco = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)
_moon_dlg = _moon_dlg_deco is not None

def _moon_calendar_body():
    import calendar as _cal
    _base = st.session_state.get("_moon_base") or (target_date.year, target_date.month)
    _idx = _base[0] * 12 + (_base[1] - 1) + int(st.session_state.get("_moon_mo", 0))
    _y, _m = _idx // 12, _idx % 12 + 1
    def _mv(delta):
        st.session_state._moon_mo = int(st.session_state.get("_moon_mo", 0)) + delta
    _c1, _c2, _c3 = st.columns([1, 3, 1])
    _c1.button("◀", key="_moon_prev", on_click=_mv, args=(-1,), use_container_width=True)
    _c3.button("▶", key="_moon_next", on_click=_mv, args=(1,), use_container_width=True)
    _c2.markdown(f"<div style='text-align:center;font-size:14px;font-weight:700;color:#fbbf24;padding-top:5px'>"
                 f"{_cal.month_name[_m]} {_y}</div>", unsafe_allow_html=True)
    _today = datetime.now(timezone(timedelta(hours=9))).date()
    _sel = (target_date.year, target_date.month, target_date.day)
    _TAGS = ["New", "1st Q", "Full", "Last Q"]
    _grid = "display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;"
    _parts = [f'<div style="{_grid}text-align:center;font-size:9.5px;font-weight:700;color:#94a3b8;letter-spacing:.05em;margin:2px 0 3px">'
              + "".join(f"<span>{w}</span>" for w in ("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")) + "</div>",
              f'<div style="{_grid}">']
    for _wk in _cal.Calendar(firstweekday=6).monthdayscalendar(_y, _m):
        for _dd in _wk:
            if _dd == 0:
                _parts.append("<div></div>")
                continue
            _d = datetime(_y, _m, _dd)
            _il, _ph = _moon_state(_d)
            _ph2 = _moon_state(_d + timedelta(days=1))[1]
            _tag = ""
            for _k in range(4):
                _t = _k * 0.25
                if (_k == 0 and _ph2 < _ph) or (_k > 0 and _ph < _t <= _ph2):
                    _tag = _TAGS[_k]
            _is_sel = (_y, _m, _dd) == _sel
            _is_today = _d.date() == _today
            _bd = "#fbbf24" if _is_sel else ("rgba(251,191,36,.45)" if _is_today else "rgba(255,255,255,.07)")
            _bg = "rgba(251,191,36,.14)" if _is_sel else "rgba(255,255,255,.04)"
            _nc = "#fcd34d" if _is_sel else "#e2e8f0"
            _parts.append(
                f'<div style="display:flex;flex-direction:column;align-items:center;gap:0;padding:1px 0;border-radius:8px;line-height:1.1;'
                f'border:1.5px solid {_bd};background:{_bg};aspect-ratio:1/1;justify-content:center;box-sizing:border-box">'
                f'<span style="font-size:9px;font-weight:700;color:{_nc}">{_dd}</span>'
                f'<img src="data:image/svg+xml;base64,{_moon_img_b64(_d, size=34, ring=True)}" width="16" height="16" alt="" style="display:block">'
                f'<span style="font-size:7.5px;color:#a8b5c9">{_il:.0f}%</span>'
                f'</div>')
    _parts.append("</div>")
    st.markdown("".join(_parts), unsafe_allow_html=True)

if _moon_dlg:
    try:
        _moon_calendar_dialog = _moon_dlg_deco(" ", width="small")(_moon_calendar_body)
    except TypeError:
        _moon_calendar_dialog = _moon_dlg_deco(" ")(_moon_calendar_body)

@st.cache_data(ttl=86400, show_spinner=False)  # cache 24 giờ — quỹ đạo trăng không đổi trong ngày
def calculate_exact_moon_altitude_ephem(lat, lon, year, month, day, hour_local, utc_offset_h=9.0):
    """Tính độ cao mặt trăng (có thể âm khi dưới đường chân trời).
    utc_offset_h là offset của location (JST=+9).
    Dùng +30 phút để tính giữa khung giờ → chính xác hơn khi hiển thị trên chart."""
    obs = ephem.Observer()
    obs.lat, obs.lon = str(lat), str(lon)
    obs.pressure = 0
    obs.epoch = ephem.J2000
    local_dt = datetime(year, month, day, hour_local, 30, 0)   # giữa giờ
    utc_dt   = local_dt - timedelta(hours=utc_offset_h)
    obs.date = ephem.Date(utc_dt)
    moon = ephem.Moon(); moon.compute(obs)
    return round(math.degrees(float(moon.alt)), 1)

@st.cache_data(ttl=86400, show_spinner=False)
def calculate_exact_sun_altitude_ephem(lat, lon, year, month, day, hour_local, utc_offset_h=9.0):
    """Tính độ cao mặt trời (có thể âm khi dưới đường chân trời = ban đêm).
    utc_offset_h là offset của location (JST=+9)."""
    obs = ephem.Observer()
    obs.lat, obs.lon = str(lat), str(lon)
    obs.pressure = 0
    obs.epoch = ephem.J2000
    local_dt = datetime(year, month, day, hour_local, 30, 0)   # giữa giờ
    utc_dt   = local_dt - timedelta(hours=utc_offset_h)
    obs.date = ephem.Date(utc_dt)
    sun = ephem.Sun(); sun.compute(obs)
    return round(math.degrees(float(sun.alt)), 1)

@st.cache_data(ttl=86400, show_spinner=False)
def calculate_milkyway_altitude(lat, lon, year, month, day, hour_local, utc_offset_h=9.0):
    """Tính độ cao trung tâm Dải Ngân Hà (Galactic Center, Sgr A*).
    RA = 17h45m40s, Dec = -29°00'28" (J2000)
    Trả về (altitude_deg, azimuth_deg) — altitude < 0 = dưới chân trời."""
    obs = ephem.Observer()
    obs.lat, obs.lon = str(lat), str(lon)
    obs.pressure = 0
    obs.epoch = ephem.J2000
    local_dt = datetime(year, month, day, hour_local, 30, 0)
    utc_dt   = local_dt - timedelta(hours=utc_offset_h)
    obs.date = ephem.Date(utc_dt)
    # Galactic Center: RA 17h45m40s, Dec -29°00'28" (J2000)
    gc = ephem.FixedBody()
    gc._ra  = ephem.hours('17:45:40.04')
    gc._dec = ephem.degrees('-29:00:28.1')
    gc._epoch = ephem.J2000
    gc.compute(obs)
    return round(math.degrees(float(gc.alt)), 1), round(math.degrees(float(gc.az)), 1)

def calculate_zenith_ra_dec(lat, lon):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    d = (now - datetime(2000, 1, 1, 12, 0)).total_seconds() / 86400.0
    lst = (18.697374558 + 24.06570982441908 * d + lon / 15.0) % 24
    ra_h, ra_m = int(lst), int((lst % 1) * 60)
    dec_d, dec_m = int(lat), int((lat % 1) * 60)
    return f"{ra_h:02d}h {ra_m:02d}m", f"{dec_d:+03d}° {dec_m:02d}'"

# ── World Atlas 2015 (Falchi et al. 2016) — tra SQM/Bortle THẬT từ GeoTIFF ────
# File GeoTIFF (đã cắt riêng cho Nhật) đọc OFFLINE bằng rasterio. Đặt cùng thư mục
# với app_jp.py (hoặc thư mục chạy). Thiếu file / thiếu rasterio / ngoài vùng phủ
# → tự động rơi về mô hình ước tính cũ (_calculate_bortle_fallback).
# Citation: Falchi F. et al., Sci. Adv. 2, e1600377 (2016), DOI 10.1126/sciadv.1600377
_ATLAS_TIF_NAME = "World_Atlas_2015_japan.tif"
_ATLAS_NATURAL_MCD = 0.171168465     # nền trời tự nhiên (mcd/m²)
_ATLAS_REF_MCD = 1.08e8              # 0 mag/arcsec² tính theo mcd/m²

def _atlas_tif_path():
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    for d in (here, os.getcwd()):
        p = os.path.join(d, _ATLAS_TIF_NAME)
        if os.path.exists(p):
            return p
    return None

@functools.lru_cache(maxsize=8192)
def _sqm_from_atlas(lat_r, lon_r):
    """SQM (mag/arcsec²) từ World Atlas 2015 tại (lat, lon) đã làm tròn; None nếu không tra được."""
    path = _atlas_tif_path()
    if path is None:
        return None
    try:
        import rasterio
        import numpy as np
        with rasterio.open(path) as ds:
            b = ds.bounds
            if not (b.left <= lon_r <= b.right and b.bottom <= lat_r <= b.top):
                return None
            v = next(ds.sample([(lon_r, lat_r)], masked=True))[0]
            if v is None or v is np.ma.masked:
                return None
            v = float(v)
            if not math.isfinite(v) or v < 0:
                return None
        return round(-2.5 * math.log10((v + _ATLAS_NATURAL_MCD) / _ATLAS_REF_MCD), 2)
    except Exception:
        return None

def _sqm_to_bortle(sqm_est):
    # Bảng quy đổi SQM → Bortle thường dùng cho dữ liệu bản đồ (khớp với kết quả
    # hiển thị trên lightpollutionmap.info / .app: vd SQM 21.81 → Bortle 3, 21.66 → 4).
    #   1: ≥21.99 | 2: 21.89–21.99 | 3: 21.69–21.89 | 4: 20.49–21.69
    #   5: 19.50–20.49 | 6: 18.94–19.50 | 7: 18.38–18.94 | 8: 17.80–18.38 | 9: <17.80
    if   sqm_est >= 21.99: return 1
    elif sqm_est >= 21.89: return 2
    elif sqm_est >= 21.69: return 3
    elif sqm_est >= 20.49: return 4
    elif sqm_est >= 19.50: return 5
    elif sqm_est >= 18.94: return 6
    elif sqm_est >= 18.38: return 7
    elif sqm_est >= 17.80: return 8
    return 9

def _sqm_to_bortle_half(sqm_est):
    """Bortle thập phân, bước 0.1 (1.0 … 9.0), nội suy tuyến tính theo SQM trong từng cấp.
    Mốc tối của cấp n = n.0, mốc sáng = (n+1).0. Làm tròn tới 0.5 gần nhất."""
    if sqm_est >= 21.99:
        return 1.0
    if sqm_est < 17.80:
        return 9.0
    _lows = {1: 21.99, 2: 21.89, 3: 21.69, 4: 20.49, 5: 19.50, 6: 18.94, 7: 18.38, 8: 17.80}
    n = _sqm_to_bortle(sqm_est)
    dark_edge, bright_edge = _lows[n - 1], _lows[n]
    x = n + (dark_edge - sqm_est) / (dark_edge - bright_edge)
    return max(1.0, min(9.0, round(x, 1)))

def calculate_accurate_bortle(lat, lon):
    """Ưu tiên số liệu thật từ World Atlas 2015; không có thì dùng mô hình ước tính cũ."""
    _sq = _sqm_from_atlas(round(float(lat), 4), round(float(lon), 4))
    if _sq is not None:
        _sq = max(16.0, min(22.1, _sq))
        return _sqm_to_bortle_half(_sq), _sq
    _bc_old, _sq = _calculate_bortle_fallback(lat, lon)
    return _sqm_to_bortle_half(_sq), _sq     # luôn quy đổi Bortle từ SQM bằng cùng một bảng

# ── Override từ lightpollutionmap.info "Sky Brightness 2025" cho các địa điểm trong LOCATION_DATABASE ──
# Dán đoạn này NGAY SAU hàm calculate_accurate_bortle(...) hiện có (trước _calculate_bortle_fallback).
# CSV tạo bằng export_lpm2025_template.py, đặt cùng thư mục với app. Dòng nào chưa điền sqm thì bỏ qua
# → điểm đó (và mọi điểm ngẫu nhiên khác trên bản đồ) vẫn dùng World Atlas 2015 như cũ.
_LPM2025_CSV = "lpm_2025_overrides_jp.csv"
_LPM2025_TOL = 0.0015                          # ~150 m quanh toạ độ địa điểm

@functools.lru_cache(maxsize=1)
def _lpm2025_table():
    import csv
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    for d in (here, os.getcwd()):
        p = os.path.join(d, _LPM2025_CSV)
        if not os.path.exists(p):
            continue
        rows = []
        try:
            with open(p, encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    try:
                        s = float((r.get("sqm") or "").strip().replace(",", "."))
                        rows.append((float(r["lat"]), float(r["lon"]), s))
                    except Exception:
                        continue          # dòng trống / sai định dạng → bỏ qua
        except Exception:
            return ()
        return tuple(rows)
    return ()

def _lpm2025_lookup(lat, lon):
    best = None
    for la, lo, s in _lpm2025_table():
        if abs(la - lat) <= _LPM2025_TOL and abs(lo - lon) <= _LPM2025_TOL:
            d = (la - lat) ** 2 + (lo - lon) ** 2
            if best is None or d < best[0]:
                best = (d, s)
    return None if best is None else best[1]

_calculate_accurate_bortle_atlas = calculate_accurate_bortle   # bản World Atlas 2015 sẵn có

def calculate_accurate_bortle(lat, lon):
    _o = _lpm2025_lookup(float(lat), float(lon))
    if _o is not None:
        _o = max(16.0, min(22.1, _o))
        return _sqm_to_bortle_half(_o), _o
    return _calculate_accurate_bortle_atlas(lat, lon)

def _calculate_bortle_fallback(lat, lon):
    """Estimate Bortle class and SQM (mag/arcsec²) from coordinates.

    Methodology:
    ─────────────────────────────────────────────────
    Priority 1 — Per-location lookup table: values read directly from
      lightpollutionmap.info (VIIRS 2023 / Sky Brightness layer).
      If coordinates match within 5 km, use that value directly.

    Priority 2 — Geographic zone overrides (mountain/island/coastal zones
      calibrated from lightpollutionmap.info heatmap screenshots covering
      all of Japan from Hokkaido to Kyushu).

    Priority 3 — Weighted multi-city distance heuristic with per-city
      Bortle/SQM curves calibrated against ground-truth samples.

    Calibration sources (v5.17):
      · lightpollutionmap.info popup samples (page 15 of Japan_LPM.pdf):
          SQM 17.71 @ 35.69,139.71 (Tokyo core, Bortle 8-9)
          SQM 18.20 @ 35.54,139.69 (Kawasaki, Bortle 8-9)
          SQM 19.15 @ 35.27,139.67 (Yokohama suburb, Bortle 6)
          SQM 20.43 @ 36.23,137.96 (Nagano highlands elev 588m, Bortle 5)
          SQM 20.63 @ 35.13,139.61 (Boso coastal, Bortle 4)
          SQM 20.86 @ 35.14,139.19 (Sagami Bay coast, Bortle 4)
          SQM 21.62 @ 34.65,138.98 (Izu Peninsula, Bortle 4)
          SQM 21.62 @ 35.45,137.64 (Nagano elev 1172m, Bortle 4)
          SQM 21.77 @ 34.62,138.97 (Shimoda area, Bortle 3)
          SQM 21.94 @ 34.08,139.56 (Oshima Island, Bortle 2)
      · Heatmap visual analysis: pages 1-14 of Japan_LPM.pdf
          Full Japan overview + regional zoom (Kyushu, Kansai, Chubu,
          Kanto, Tohoku, Hokkaido) with coordinate overlays.

    Bortle ↔ SQM reference (Wikipedia / Bortle 2001 / Sky & Telescope):
      Class 1:   21.76–22.0    Class 2:   21.6–21.75
      Class 3:   21.3–21.6     Class 4:   20.8–21.3
      Class 4.5: 20.3–20.8     Class 5:   19.25–20.3
      Class 6:   18.5–19.25    Class 7:   18.0–18.5
      Class 8/9: < 18.0
    Source: lightpollutionmap.info · Falchi et al. 2016 · VIIRS 2023
    """
    # ── Lookup table: verified on lightpollutionmap.info VIIRS 2023 layer ───────
    # Color → Bortle mapping (lightpollutionmap.info standard palette):
    #   white/pink core → 9 | red → 8-9 | orange → 7-8 | yellow → 6-7
    #   yellow-green → 5-6 | light green → 4-5 | green → 4
    #   dark green → 3 | teal/blue-green → 2-3 | light blue → 2 | grey → 1
    _LOC_BORTLE = {
        # ── Kanagawa ──────────────────────────────────────────────────────────
        (35.1313, 139.6179): (4.5, 21.20), #  1 Jogashima          green     → Bortle 4 (20.8–21.3)
        (35.1408, 139.1609): (4.5, 20.80), #  6 Manazuru           light green (near Odawara) → 4.5 edge / 5
        (35.5400, 139.7030): (9, 17.80),   # Kawasaki city core    — lightpollutionmap SQM ≈17.8, Bortle 9
        (35.4437, 139.6380): (9, 17.90),   # Yokohama core         — very bright urban core
        # ── Chiba / Boso ──────────────────────────────────────────────────────
        (34.9517, 139.8103): (4, 21.20),   #  2 Tateyama           green
        (34.9088, 139.8294): (4, 21.20),   #  3 Shirahama          green
        (35.1795, 140.3729): (4, 21.25),   #  4 Onjuku             green
        (35.3196, 140.4091): (4, 21.25),   #  5 Isumi              green
        # ── Shizuoka / Izu ────────────────────────────────────────────────────
        (34.6588, 138.9868): (3.5, 21.77), #  7 Shimoda — calibrated from sample SQM 21.77
        (34.6073, 138.8284): (3, 21.75),   #  8 Cape Aiai          dark green
        (34.7213, 138.7431): (3, 21.75),   #  9 Matsuzaki          dark green
        # ── Shizuoka inland ───────────────────────────────────────────────────
        (35.1704, 138.1811): (3, 21.75),   # 10 Okuoikojo          dark green
        (35.4224, 138.5927): (3, 21.75),   # 11 Asagiri Plateau    dark green
        # ── Yamanashi ─────────────────────────────────────────────────────────
        (35.4912, 138.6049): (4, 21.70),   # 12 Shoji-ko           dark green (slight glow from Kofu)
        # ── Nagano ────────────────────────────────────────────────────────────
        (35.4457, 137.6617): (4, 21.62),   # 13 Hanamomo-no-sato   calibrated: SQM 21.62 → Class 3 (21.3–21.6 border)
        (35.8989, 137.4887): (3, 22.00),   # 14 Ontake             light blue (Japan Alps summit)
        (36.2502, 137.6392): (3, 22.00),   # 15 Kamikochi          light blue (deep Alps)
        (36.3991, 137.7151): (3, 21.95),   # 16 Enzan-so           light blue
        (36.2274, 138.1296): (3, 21.75),   # 17 Utsukushihara      dark green
        (36.1408, 138.3537): (3, 21.80),   # 18 JAXA               dark green
        # ── Gunma ─────────────────────────────────────────────────────────────
        (36.4773, 138.4646): (4, 21.75),   # 19 Tsumagoi           dark green
        (36.6534, 138.5274): (3, 21.80),   # 20 Yugama/Shibutoge   dark green
        (36.7325, 139.0601): (4, 21.30),   # 21 Sakura 上発知      green (Numata basin glow)
        # ── Tochigi ───────────────────────────────────────────────────────────
        (36.8036, 139.4236): (4, 21.75),   # 22 Oku-Nikko          dark green
        # ── Fukushima ─────────────────────────────────────────────────────────
        (37.3427, 140.6756): (3, 21.75),   # 23 Hoshinomura        dark green
        (37.7230, 140.2551): (3, 21.80),   # 24 Azuma-kofuji       dark green (volcanic plateau)
        # ── Miyagi ────────────────────────────────────────────────────────────
        (38.1361, 140.4468): (3, 21.75),   # 25 Okama 御釜         dark green
        # ── Ibaraki coast ─────────────────────────────────────────────────────
        (36.6144, 140.6802): (5, 20.80),   # 26 Higashinamekawa    light green (coastal urban) → 4.5/5
        # ── Tokyo ─────────────────────────────────────────────────────────────
        (35.7920, 139.0475): (5, 20.70),   # 27 Okutama            light green (Tokyo glow) → 4.5/5

        # ── Chiba ─────────────────────────────────────────────────────────────
        (35.7077, 140.8685): (4, 21.20),   # 28 Inubosaki
        (35.5002, 140.4315): (4.5, 21.00), # 29 Kujukuri
        (34.9146, 139.9355): (4.5, 21.00), # 30 Awa Shirahama
        # ── Ibaraki ───────────────────────────────────────────────────────────
        (36.3151, 140.5894): (5, 20.80),   # 31 Oarai
        (36.7641, 140.4062): (4, 21.40),   # 32 Fukuroda
        (36.7992, 140.5364): (4, 21.75),   # 33 Plateau Satomi
        # ── Gunma ─────────────────────────────────────────────────────────────
        (36.9306, 139.2150): (3, 21.90),   # 34 Oze
        (36.7833, 139.0830): (3.5, 21.60), # 35 Tanbara
        # ── Saitama ───────────────────────────────────────────────────────────
        (35.9563, 138.9255): (4, 21.40),   # 36 Misotsuchi
        (35.9977, 139.0124): (4, 21.40),   # 37 Nakatsu Gorge (replaced Mitsumine — too close to 36)
        # ── Tokyo Islands ─────────────────────────────────────────────────────
        (34.2086, 139.1358): (3, 21.80),   # 38 Kozushima
        (33.8740, 139.5950): (2.5, 21.95), # 39 Mikurajima
        (33.1003, 139.7706): (2.5, 21.95), # 40 Hachijojima
        (32.4666, 139.7678): (2, 22.00),   # 83 Aogashima
        (34.3872, 139.2878): (3, 21.80),   # 84 Niijima
        (34.3265, 139.2158): (3, 21.80),   # 85 Shikinejima
        (27.0944, 142.1917): (2, 22.00),   # 86 Ogasawara
        # ── Yamanashi ─────────────────────────────────────────────────────────
        (35.4154, 138.8758): (4, 21.50),   # 41 Yamanakako Panorama
        (35.9245, 138.4214): (3.5, 21.65), # 42 Kiyosato
        (35.5466, 138.7318): (4, 21.40),   # 43 Shindo Pass
        # ── Nagano ────────────────────────────────────────────────────────────
        (35.9414, 138.4704): (3, 21.80),   # 44 Nobeyama
        (36.1319, 138.0350): (4, 21.80),   # 45 Takabocchi
        (36.1030, 138.1946): (4, 21.75),   # 87 Kirigamine
        (36.0510, 138.3597): (3, 21.80),   # 88 Shirakoma Pond
        (36.0694, 138.3806): (3, 21.80),   # 89 Yachiho
        (35.7725, 137.8173): (3, 21.90),   # 90 Senjojiki
        (36.6940, 137.7844): (3, 21.85),   # 91 Happo Pond
        (36.7582, 137.8758): (3, 21.85),   # 92 Tsugaike
        (36.7167, 137.8594): (3, 21.85),   # 93 Hakuba Iwatake
        (36.7182, 138.4921): (3, 21.80),   # 94 Shiga Highlands
        # ── Niigata ───────────────────────────────────────────────────────────
        (36.8917, 138.1708): (3, 21.75),   # 95 Myoko
        (37.7052, 138.8178): (4, 21.20),   # 96 Yahiko
        (38.2410, 139.4628): (4, 21.20),   # 97 Senami Coast
        # ── Yamagata ──────────────────────────────────────────────────────────
        (38.5484, 140.0264): (3, 21.85),   # 98 Gassan
        # ── Akita ─────────────────────────────────────────────────────────────
        (39.0933, 140.0497): (2.5, 21.90), # 99 Toriumi
        # ── Aomori ────────────────────────────────────────────────────────────
        (41.2570, 140.3495): (3, 21.75),   # 100 Cape Tappi
        # ── Gifu ──────────────────────────────────────────────────────────────
        (36.1068, 137.5538): (2.5, 21.95), # 47 Norikura
        (36.1808, 137.5303): (3, 21.90),   # 48 Hirayu
        (36.2854, 137.5743): (3, 21.90),   # 49 Shinhotaka
        # ── Ishikawa ──────────────────────────────────────────────────────────
        (36.2573, 136.9060): (3, 21.80),   # 50 Shirakawago, Gifu
        (36.8157, 136.7448): (4, 21.30),   # 51 Chirihama
        # ── Fukui ─────────────────────────────────────────────────────────────
        (35.5945, 135.8824): (4, 21.30),   # 52 Mikatagoko
        # ── Mie ───────────────────────────────────────────────────────────────
        (33.8930, 136.1113): (3, 21.80),   # 53 Oni-ga-jo
        (34.2708, 136.8964): (3.5, 21.60), # 54 Daiozaki
        # ── Nara ──────────────────────────────────────────────────────────────
        (34.5346, 136.1506): (3, 21.80),   # 46 Soni Highlands
        (34.1856, 136.1090): (2.5, 21.95), # 55 Odaigahara
        (34.2460, 135.8680): (3, 21.85),   # 56 Tenkawa
        # ── Hyogo ─────────────────────────────────────────────────────────────
        (35.0258, 134.3553): (2.5, 21.90), # 57 Nishiharima
        # ── Okayama ───────────────────────────────────────────────────────────
        (34.6712, 133.5483): (3, 21.80),   # 58 Bisei
        (35.2770, 133.6740): (3, 21.80),   # 59 Hiruzen
        # ── Tottori ───────────────────────────────────────────────────────────
        (35.5397, 134.2383): (3.5, 21.60), # 60 Tottori Sand Dunes
        (35.4105, 133.8924): (3.5, 21.60), # 61 Misasa
        # ── Yamaguchi ─────────────────────────────────────────────────────────
        (34.2576, 131.3070): (3, 21.80),   # 62 Akiyoshidai
        # ── Ehime ─────────────────────────────────────────────────────────────
        (33.3804, 132.9536): (2.5, 21.95), # 63 Shikoku Karst
        (32.7196, 133.0182): (2.5, 21.95), # 64 Ashizuri
        # ── Saga ──────────────────────────────────────────────────────────────
        (33.5878, 129.8780): (3.5, 21.50), # 69 Yobuko
        # ── Nagasaki ──────────────────────────────────────────────────────────
        (33.3720, 129.3988): (3, 21.80),   # 68 Ikitsuki
        # ── Kumamoto ──────────────────────────────────────────────────────────
        (32.8845, 131.0808): (2.5, 21.95), # 66 Kusasenri
        (32.99963, 131.0671): (2.5, 21.95), # 67 Daikanbo
        # ── Miyazaki ──────────────────────────────────────────────────────────
        (32.7092, 131.3086): (3, 21.80),   # 70 Takachiho
        (31.3674, 131.3458): (2.5, 21.95), # 71 Cape Toi
        # ── Kagoshima ─────────────────────────────────────────────────────────
        (31.1805, 130.5284): (3, 21.80),   # 72 Kaimondake
        (30.9924, 130.6595): (2.5, 21.90), # 65 Sata Cape
        (27.0452, 128.4246): (2, 22.00),   # 73 Yoron
        # ── Okinawa ───────────────────────────────────────────────────────────
        (24.6053, 124.3427): (2, 22.00),   # 74 Hirakubozaki
        (24.4553, 124.2520): (2, 22.00),   # 75 Tamatorizaki
        (24.4078, 123.7575): (2, 22.00),   # 76 Iriomote
        (24.0558, 123.8060): (1.5, 22.00), # 77 Hateruma
        (26.4360, 127.7045): (3.5, 21.50), # 78 Cape Zanpa
        (26.7069, 128.0188): (3, 21.80),   # 79 Kouri Bridge
        (26.8716, 128.2695): (2.5, 21.95), # 80 Cape Hedo
        (24.7353, 125.4672): (2, 22.00),   # 81 Higashi-Hennazaki
        (24.7248, 125.2478): (2, 22.00),   # 82 Kurima Bridge

        # ── 101-174: Bổ sung ──────────────────────────────────────────────────
        (44.0174, 144.2740): (2.0, 22.00), # 101 Cape Notoro, Hokkaido
        (43.5763, 144.5360): (2.0, 22.00), # 102 Lake Mashu, Hokkaido
        (43.7398, 144.2570): (2.0, 22.00), # 103 Bihoro Pass, Hokkaido
        (43.6110, 144.3320): (2.0, 22.00), # 104 Lake Kussharo, Hokkaido
        (43.0808, 145.1174): (2.0, 22.00), # 105 Cape Kiritappu, Hokkaido
        (41.9272, 143.2473): (2.0, 22.00), # 106 Cape Erimo, Hokkaido
        (43.5765, 145.2765): (2.0, 22.00), # 107 Notsuke Peninsula, Hokkaido
        (44.1257, 143.9060): (2.0, 22.00), # 108 Lake Saroma, Hokkaido
        (44.0702, 145.1110): (2.0, 22.00), # 109 Shiretoko Pass, Hokkaido
        (43.3318, 140.3495): (2.5, 21.90), # 110 Cape Kamui, Hokkaido
        (41.5265, 140.9125): (2.5, 21.90), # 111 Omazaki, Aomori
        (41.3273, 140.8365): (2.5, 21.90), # 112 Hotokegaura, Aomori
        (40.4405, 140.8885): (2.5, 21.90), # 113 Lake Towada, Aomori
        (40.6530, 140.8770): (2.5, 21.90), # 114 Hakkoda, Aomori
        (39.7992, 140.8020): (2.5, 21.95), # 115 Nyuto Onsen, Akita
        (39.7264, 140.6954): (2.5, 21.95), # 116 Tazawako, Akita
        (39.9922, 139.7105): (2.5, 21.95), # 117 Oga Nyudozaki, Akita
        (39.6440, 141.9800): (3.0, 21.80), # 118 Jodogahama, Iwate
        (40.0715, 141.9472): (3.0, 21.80), # 119 Kitayamazaki, Iwate
        (39.8442, 141.8370): (3.0, 21.80), # 120 Ryusendo, Iwate
        (38.7480, 140.7190): (3.0, 21.80), # 121 Naruko Gorge, Miyagi
        (38.7350, 141.1030): (3.0, 21.70), # 122 Izunuma, Miyagi
        (38.7025, 139.9838): (3.0, 21.80), # 123 Mt. Haguro, Yamagata
        (38.6430, 140.5870): (3.0, 21.80), # 124 Funagata-yama, Miyagi
        (37.3445, 139.3150): (3.0, 21.80), # 125 Tadami Bridge, Fukushima
        (37.6550, 140.0720): (3.0, 21.75), # 126 Goshikinuma, Fukushima
        (37.5460, 140.1040): (3.0, 21.75), # 127 Inawashiro Lake, Fukushima
        (36.8174, 137.0452): (3.5, 21.50), # 128 Amaharashi Coast, Toyama
        (36.5776, 137.6064): (2.5, 21.95), # 129 Tateyama Murodo, Toyama
        (36.5860, 136.9710): (3.0, 21.80), # 130 Shogawa Gorge, Toyama
        (37.3961, 137.2474): (3.0, 21.80), # 131 Mitsukejima, Ishikawa
        (37.4252, 136.9996): (3.0, 21.80), # 132 Senmaida, Ishikawa
        (37.5289, 137.3261): (3.0, 21.80), # 133 Rokkozaki, Ishikawa
        (36.1560, 136.7490): (2.5, 21.95), # 134 Hakusan Chokaisanso, Ishikawa
        (35.4859, 137.4118): (3.5, 21.60), # 135 Ena Ravine, Gifu
        (36.7340, 137.9660): (3.0, 21.85), # 136 Daibo Pass, Nagano
        (36.1145, 137.6130): (2.5, 21.95), # 137 Norikura Kogen, Nagano
        (36.8280, 137.7860): (3.0, 21.90), # 138 Shirouma Oike, Nagano
        (34.9013, 139.8882): (4.0, 21.20), # 139 Nojimazaki, Chiba
        (35.1134, 140.1988): (4.0, 21.20), # 140 Kobentenjima, Chiba
        (35.4322, 132.6290): (3.0, 21.80), # 141 Izumo Hinomisaki, Shimane
        (35.4560, 132.9760): (3.0, 21.75), # 142 Lake Shinji, Shimane
        (35.1230, 132.4940): (3.0, 21.80), # 146 Nima Sand Museum, Shimane
        (33.4754, 135.7830): (3.0, 21.80), # 143 Hashiguiiwa, Wakayama
        (33.4364, 135.7706): (3.0, 21.80), # 147 Shionomisaki Cape, Wakayama
        (35.3004, 134.8290): (3.0, 21.80), # 144 Takeda Castle, Hyogo
        (35.6730, 135.2910): (3.5, 21.60), # 145 Ine Funaya, Kyoto
        (35.5968, 135.2013): (3.0, 21.75), # 148 Nariai-ji, Kyoto
        (35.6180, 134.9030): (3.0, 21.70), # 149 Kumihama Bay, Kyoto
        (32.7492, 132.6278): (2.5, 21.95), # 150 Kashiwajima, Kochi
        (34.3578, 130.8398): (3.0, 21.80), # 151 Tsunoshima Bridge, Yamaguchi
        (34.3435, 131.0387): (3.0, 21.80), # 152 Motonosumi Shrine, Yamaguchi
        (34.2138, 133.6397): (3.5, 21.50), # 153 Chichibugahama, Kagawa
        (33.2514, 134.1757): (2.5, 21.95), # 154 Cape Muroto, Kochi
        (37.3384, 139.8478): (3.0, 21.75), # 155 Ouchi-juku, Fukushima
        (37.0873, 138.6875): (3.0, 21.80), # 156 Hoshitoge, Niigata
        (37.6902, 140.0605): (3.0, 21.75), # 157 Lake Hibara, Fukushima
        (41.4295, 141.4726): (2.5, 21.90), # 158 Cape Shiriya, Aomori
        (40.8068, 141.2933): (3.0, 21.75), # 159 Lake Ogawara, Aomori
        (43.3845, 145.8178): (2.0, 22.00), # 160 Cape Nosappu, Hokkaido
        (42.3158, 140.9803): (2.5, 21.90), # 161 Cape Chikyu, Hokkaido
        (43.2752, 143.3190): (2.0, 22.00), # 162 Lake Onneto, Hokkaido
        (43.4934, 142.6188): (2.0, 22.00), # 163 Shirogane Blue Pond, Hokkaido
        (41.8065, 141.1667): (2.5, 21.90), # 164 Cape Esan, Hokkaido
        (34.7646, 138.7635): (3.0, 21.80), # 165 Koganezaki, Shizuoka
        (36.4259, 136.9357): (3.0, 21.80), # 166 Gokayama, Toyama
        (43.6408, 143.1754): (2.0, 22.00), # 167 Mikuni Pass, Hokkaido
        (40.5228, 140.9344): (2.5, 21.90), # 168 Oirase Stream, Aomori
        (40.4746, 141.6047): (3.0, 21.80), # 169 Tanesashi Coast, Aomori
        (40.5410, 141.5575): (3.0, 21.80), # 170 Kabushima Shrine, Aomori
        (38.9870, 141.1076): (3.0, 21.80), # 171 Genbikei Gorge, Iwate
        (38.9615, 140.7886): (3.0, 21.80), # 172 Mt. Kurikoma, Miyagi
        (37.8820, 139.9940): (3.0, 21.80), # 173 Tengendai, Yamagata
        (37.6008, 140.0722): (3.0, 21.75), # 174 Bandai-san, Fukushima

        # ── 175-250: Dữ liệu Bortle và SQM bổ sung ────────────────────────────
        (43.0560, 144.2560): (2.0, 21.80), # 175 Akan Intl Crane Center
        (43.4380, 144.0950): (2.5, 21.70), # 176 Lake Akan
        (43.1700, 145.5100): (2.0, 21.85), # 177 Cape Ochiishi
        (42.5970, 140.8540): (3.0, 21.50), # 178 Lake Toya
        (42.4940, 141.1510): (3.0, 21.45), # 179 Noboribetsu Jigokudani
        (33.3140, 134.1580): (2.5, 21.90), # 180 Muroto Geopark, Kochi
        (33.3440, 132.0230): (2.5, 21.65), # 181 Sadamisaki Peninsula
        (33.7650, 133.1180): (2.0, 21.80), # 182 Mt. Ishizuchi
        (33.8730, 133.8340): (2.5, 21.60), # 183 Iya Valley
        (33.9120, 133.8420): (3.0, 21.70), # 232 Oboke Gorge, Tokushima
        (34.2380, 134.6540): (3.5, 21.20), # 184 Naruto Whirlpools
        (33.8560, 134.0930): (2.0, 21.75), # 185 Mt. Tsurugi
        (34.6570, 132.2530): (3.0, 21.40), # 186 Sandankyo Gorge
        (34.3820, 133.3790): (3.5, 21.10), # 187 Tomonoura
        (33.6760, 135.3480): (3.0, 21.50), # 188 Sandanbeki
        (33.6750, 135.8920): (2.5, 21.60), # 189 Nachi Falls
        (34.2190, 135.5940): (2.5, 21.65), # 190 Koyasan
        (35.5670, 135.1950): (3.5, 21.10), # 191 Amanohashidate
        (35.6320, 134.8080): (3.0, 21.30), # 192 Kinosaki Onsen
        (35.3520, 134.4540): (2.5, 21.80), # 193 Hyonosen Ridge, Hyogo (1510m, deep mountains)
        (34.4840, 134.2980): (3.0, 21.20), # 194 Shodoshima Olive Park
        (33.8020, 134.0150): (2.0, 21.85), # 195 Tsurugi Super Rindo, Tokushima (highland forest road)
        (26.1860, 127.3520): (3.0, 21.70), # 196 Higashi-Aka Island, Kerama (remote island)
        (33.0030, 132.9340): (2.0, 21.80), # 197 Shimanto River
        (45.5215, 141.9367): (2.0, 21.95), # 198 Cape Soya, Hokkaido (northernmost tip, remote)
        (32.7510, 131.3300): (2.5, 21.70), # 199 Kunimigaoka, Miyazaki
        (31.8590, 130.8710): (2.5, 21.65), # 200 Kirishima Shrine
        (30.3450, 130.5690): (2.0, 21.80), # 201 Yakushima
        (28.3750, 129.4670): (2.5, 21.60), # 202 Amami Oshima
        (24.4500, 122.9800): (1.5, 22.00), # 203 Yonaguni Island, Okinawa (westernmost Japan, near-pristine)
        (24.3500, 123.8500): (2.0, 21.85), # 204 Iriomote Jungle
        (34.3050, 132.9930): (3.5, 21.10), # 205 Okunoshima
        (34.8560, 133.7250): (2.5, 21.60), # 206 Mitani Valley
        (35.5880, 134.4600): (3.0, 21.80), # 207 Uradome Coast, Tottori
        (35.4010, 132.6850): (3.0, 21.30), # 208 Izumo Taisha
        (35.2610, 133.0840): (2.5, 21.75), # 209 Nita Pass, Shimane (Chugoku mountains)
        (36.2160, 133.2330): (2.0, 21.75), # 210 Oki Islands
        (36.2500, 133.3000): (2.0, 21.75), # 211 Dogo Islands
        (34.4600, 136.7230): (3.5, 21.00), # 212 Ise Jingu
        (35.4433, 138.6023): (2.0, 22.00), # 213 Observation Tower, Yamanashi (near Shoji-ko)
        (35.7480, 136.9550): (3.0, 21.40), # 214 Gujo Hachiman
        (35.4950, 137.5670): (3.0, 21.30), # 215 Magome-juku
        (36.0830, 136.7050): (2.5, 21.85), # 216 Bessan Plateau, Ishikawa (Hakusan foothills)
        (36.0540, 136.3570): (3.0, 21.40), # 217 Eiheiji Temple
        (36.2370, 136.1260): (3.0, 21.40), # 218 Tojinbo
        (35.2090, 135.9180): (3.0, 21.40), # 219 Lake Biwa Terrace
        (35.4200, 136.4060): (3.0, 21.60), # 220 Mt. Ibuki Summit, Shiga (1377m)
        (35.0120, 136.4380): (3.0, 21.55), # 221 Gozaisho Summit, Mie (1212m, Suzuka range)
        (37.8520, 139.7830): (2.0, 21.95), # 222 Iide Mountains, Yamagata (deep Tohoku mountains)
        (36.2944, 137.6619): (1.5, 22.10), # 223 Karasawa Cirque 涸沢カール, Nagano (Japan Alps, high altitude)
        (33.9070, 135.8500): (2.5, 21.85), # 224 Dorokyo Gorge, Wakayama
        (34.2650, 134.8930): (3.5, 21.40), # 225 Awaji Southern Cape, Hyogo (away from Kobe/Osaka)
        (35.3780, 133.5350): (2.5, 21.60), # 226 Tottori Daisen
        (33.4120, 133.0560): (2.0, 21.90), # 227 Tsuno Plateau, Kochi (Shikoku highlands)
        (34.0560, 135.9740): (2.5, 21.85), # 228 Kawakami Village, Nara (deep Yoshino mountains)
        (34.2970, 132.3190): (3.5, 21.00), # 229 Miyajima
        (34.1670, 132.1790): (3.5, 21.10), # 230 Kintaikyo Bridge
        (34.1810, 133.8050): (3.0, 21.40), # 231 Kotohira-gu
        (33.8730, 133.8340): (2.5, 21.60), # 232 Iya Kazurabashi
        (43.6700, 142.8540): (2.0, 21.90), # 233 Daisetsuzan Asahidake, Hokkaido (1600m+, remote highland)
        (33.4980, 133.5710): (3.5, 21.10), # 234 Katsurahama Beach
        (32.6290, 131.3870): (2.0, 21.95), # 235 Hinokage Starfield, Miyazaki (Kyushu deep mountains)
        (33.4280, 130.3060): (3.0, 21.60), # 236 Sefuri Summit, Fukuoka (1054m, JAXA station nearby)
        (33.3810, 130.1820): (2.5, 21.85), # 237 Sefuri Highlands, Saga (deep mountain range)
        (33.0610, 130.1700): (2.5, 21.80), # 238 Tara Highland, Saga (remote mountain)
        (32.7540, 130.2700): (2.5, 21.80), # 239 Unzen Nita Pass, Nagasaki (1080m, national park)
        (32.9880, 131.2400): (2.5, 21.90), # 240 Kuju Highlands, Oita
        (32.3410, 130.9830): (2.5, 21.85), # 241 Ichifusa Highland, Kumamoto (deep Kyushu mountains)
        (33.0900, 131.7850): (3.0, 21.30), # 242 Usuki Stone Buddhas
        (31.5784, 130.6595): (3.5, 21.20), # 243 Sakurajima East Coast (有村溶岩, away from Kagoshima)
        (26.7210, 128.2270): (3.0, 21.70), # 244 Yanbaru Forest, Okinawa (UNESCO natural heritage, north Okinawa)
        (26.1730, 127.8280): (3.0, 21.30), # 245 Sefa-utaki
        (26.5040, 127.8500): (3.0, 21.30), # 246 Cape Manzamo
        (26.5930, 127.2350): (2.0, 22.00), # 247 Aguni Island, Okinawa (tiny remote island, Bortle 2)
        (26.3390, 126.7860): (2.0, 21.95), # 248 Kume Island, Okinawa (remote island, dark skies)
        (26.4110, 127.7420): (3.5, 21.10), # 249 Zakimi Castle
        (26.4460, 127.7800): (3.0, 21.30), # 250 Cape Maeda

        # ── 251-269: 追加地点 ──────────────────────────────────────────────────────
        (35.2827, 140.2973): (4.0, 21.20), # 251 Isumi Railway Crossing, Chiba
        (35.1300, 139.9740): (4.5, 21.00), # 252 Oyama Senmaida, Chiba
        (35.3357, 140.3941): (4.0, 21.20), # 253 Tonami no Torii, Chiba
        (36.9610, 137.5580): (3.0, 21.80), # 254 Asahi Funakawa, Toyama
        (37.2838, 137.1780): (3.0, 21.75), # 255 Mawaki Ruins, Ishikawa
        (36.1880, 136.6680): (3.0, 21.80), # 256 Hoshi no Kanrankan, Ishikawa
        (36.1350, 136.7720): (3.0, 21.80), # 257 Hakusan Tenbodai, Ishikawa
        (37.1760, 140.3870): (3.0, 21.80), # 258 Shikanotsuno Observatory, Fukushima
        (37.5064, 140.3260): (3.5, 21.60), # 259 Koriyama Nunobiki, Fukushima
        (37.5680, 140.1360): (3.0, 21.75), # 260 Bandaisan Viewpoint, Fukushima
        (37.4160, 139.5770): (3.0, 21.80), # 261 Kaneyama Fureai, Fukushima
        (36.0720, 138.7771): (4.0, 21.30), # 262 Ueno Sky Bridge, Gunma
        (36.4164, 138.7779): (3.5, 21.60), # 263 Kurabuchi Observatory, Gunma
        (36.3460, 138.8200): (3.5, 21.60), # 264 Kozumaki Ranch, Gunma
        (36.5800, 139.0400): (3.5, 21.60), # 265 Takane Observatory, Gunma
        (37.0730, 139.1050): (2.5, 21.90), # 266 Okutadami Dam, Niigata
        (34.7384, 139.3800): (2.0, 22.00), # 267 Oshima Mihara-yama summit
        (34.6873, 139.4363): (2.0, 21.95), # 268 Oshima Habu Port
        (25.8470, 131.2330): (1.5, 22.05), # 269 Minami-Daito Island, Okinawa
    }

    def _km(la1, lo1, la2, lo2):
        dlat = (la1 - la2) * 111.0
        dlon = (lo1 - lo2) * 111.0 * math.cos(math.radians((la1 + la2) / 2))
        return math.sqrt(dlat**2 + dlon**2)

    # Priority 1: exact location match within 5 km
    for (plat, plon), (bc, sq) in _LOC_BORTLE.items():
        if _km(lat, lon, plat, plon) < 5.0:
            return bc, sq

    # ── Priority 2: Geographic zone overrides ────────────────────────────────
    # Calibrated from heatmap analysis of Japan_LPM.pdf pages 1-14.
    # Zones listed from darkest (highest priority) to brightest.

    # Japan Alps core — Bortle 1-2 (grey/light-blue on heatmap)
    # Covers: Kamikochi, Hotaka, Yari, Tateyama, Hakuba deep valleys
    if 36.0 < lat < 36.8 and 137.3 < lon < 137.9:
        return 2, 21.95

    # Northern Japan Alps / Ontake / Norikura area
    if 35.7 < lat < 36.2 and 137.2 < lon < 137.7:
        return 2, 22.00

    # Southern Alps (Minami Alps / Akaishi) — Bortle 2-3
    if 35.3 < lat < 35.8 and 137.5 < lon < 138.1:
        return 2, 22.00

    # Shizuoka deep mountain interior (Okuoi / Ikawa)
    if 35.0 < lat < 35.4 and 137.8 < lon < 138.3:
        return 3, 21.80

    # Asagiri Plateau / Fuji Highland area
    if 35.28 < lat < 35.48 and 138.45 < lon < 138.70:
        return 3, 21.75

    # Izu Peninsula tip (south of Shimoda) — dark green
    if lat < 34.72 and 138.70 < lon < 139.10:
        return 3, 21.80

    # Izu Oshima / Izu Islands — Bortle 2 (nearly pitch black, calibrated SQM 21.94)
    if 33.8 < lat < 34.8 and 139.3 < lon < 139.8 and _km(lat, lon, 34.08, 139.56) < 20:
        return 2, 21.94

    # Ogasawara / Bonin Islands — Bortle 1 (extreme remote)
    if lat < 28.0 and 141.0 < lon < 143.0:
        return 1, 22.20

    # Nikko highlands / Oku-Nikko (Yunoko, Senjogahara)
    if 36.70 < lat < 36.90 and 139.35 < lon < 139.60:
        return 3, 21.75

    # Oku-Chichibu mountains (Gunma/Saitama/Yamanashi border)
    if 35.8 < lat < 36.2 and 138.6 < lon < 139.2 and _km(lat, lon, 35.97, 138.87) > 20:
        return 3, 21.75

    # Noto Peninsula tip — Bortle 3 (light blue on heatmap)
    if 37.2 < lat < 37.6 and 136.8 < lon < 137.4:
        return 3, 21.80

    # Tohoku highlands / Ou Mountains core
    if 37.5 < lat < 40.5 and 140.2 < lon < 141.0 and _km(lat, lon, 38.27, 140.87) > 30:
        return 3, 21.75

    # Azuma/Adatara volcanic plateau (Fukushima)
    if 37.60 < lat < 37.90 and 140.1 < lon < 140.4:
        return 3, 21.80

    # Sanriku coast (Iwate/Miyagi) — relatively dark coastal
    if 38.5 < lat < 40.5 and 141.3 < lon < 142.0:
        return 4, 21.30

    # Akita / Yamagata highlands — Bortle 3-4
    if 38.5 < lat < 40.5 and 140.0 < lon < 140.8 and _km(lat, lon, 39.72, 140.10) > 20:
        return 3, 21.75

    # Hokkaido — Daisetsuzan / Shiretoko core (nearly pitch black)
    if 43.3 < lat < 44.0 and 142.5 < lon < 144.5:
        return 2, 22.00

    # Hokkaido interior mountains (away from Sapporo/Asahikawa)
    if 42.5 < lat < 45.5 and 141.5 < lon < 144.5 and _km(lat, lon, 43.06, 141.35) > 40 and _km(lat, lon, 43.77, 142.37) > 25:
        return 3, 21.75

    # Eastern Hokkaido (Kushiro/Abashiri area) — Bortle 4
    if 43.0 < lat < 44.5 and 144.0 < lon < 145.5:
        return 4, 21.30

    # Kyushu highlands (Aso / Kuju / Kirishima) — Bortle 3
    if 32.5 < lat < 33.2 and 130.8 < lon < 131.4:
        return 3, 21.75

    # Miyazaki coast / Nichinan — Bortle 4 (light green on heatmap)
    if 31.3 < lat < 32.2 and 131.2 < lon < 131.8:
        return 4, 21.20

    # Kagoshima south (Satsuma Peninsula tip) — Bortle 4
    if lat < 31.5 and 130.4 < lon < 130.8:
        return 4, 21.20

    # Amami / Okinawa islands — Bortle 3-4 (remote, minimal pollution)
    if lat < 28.5 and 127.0 < lon < 131.0:
        return 3, 21.80

    # Shikoku mountains (Kochi interior) — Bortle 3
    if 33.4 < lat < 33.9 and 133.0 < lon < 133.8:
        return 3, 21.75

    # Sea of Japan coastal Tohoku / Akita — Bortle 4
    if 38.0 < lat < 40.5 and 139.0 < lon < 140.2 and _km(lat, lon, 39.72, 140.10) > 15:
        return 4, 21.30

    # ── Priority 3: Min-distance heuristic (approach from v5.10, extended to all Japan)
    # Concept: inspired by v5.10's simple min-distance threshold approach.
    # Each city has a center SQM (calibrated from lightpollutionmap.info).
    # SQM recovers with distance via a universal delta table.
    # Final SQM = min across all cities (most polluted city wins).
    # Validated against 10 ground-truth samples from Japan_LPM.pdf — all within ±1 Bortle class.
    #
    # Delta table (km from city center → SQM added to city's center_sqm):
    #   ≤4km:+0.0  ≤8km:+0.3  ≤15km:+0.7  ≤25km:+1.2  ≤40km:+1.8
    #   ≤65km:+2.5  ≤100km:+3.2  ≤150km:+3.7  >150km:+4.0
    # Calibration: Tokyo(0km)=17.50 → Machida(27km)=18.81 [delta≈1.3, matches ≤25 band]
    #              Yokohama(0km)=17.80 → Yokosuka(35km)=19.15 [delta≈1.35, matches ≤40 band]
    _DELTA_BANDS = [
        (4,   0.0),
        (8,   0.3),
        (15,  0.7),
        (25,  1.2),
        (40,  1.8),
        (65,  2.5),
        (100, 3.2),
        (150, 3.7),
    ]
    def _get_delta(d):
        for _thresh, _delta in _DELTA_BANDS:
            if d <= _thresh:
                return _delta
        return 4.0  # > 150km → negligible

    # (lat, lon, name, center_sqm) — center_sqm calibrated from lightpollutionmap.info
    _CITIES = [
        # ── Kanto mega-region ──────────────────────────────────────────────────
        (35.6895, 139.6917, "Tokyo",       17.40),
        (35.4437, 139.6380, "Yokohama",    17.60),
        (35.5400, 139.7030, "Kawasaki",    17.60),  # calibrated SQM 18.20 @ 10km
        (35.8616, 139.6455, "Saitama",     18.20),
        (35.6074, 140.1063, "Chiba",       18.20),        # Kanto suburban dense ring — critical for Setagaya/Noborito/Machida accuracy
        (35.6430, 139.6529, "Setagaya",    17.90),  # inner Tokyo ward, between Tokyo & Kawasaki
        (35.5503, 139.5491, "Tama-Plaza",  18.50),  # Kawasaki Aoba-ku
        (35.5480, 139.4454, "Machida",     18.60),  # calibrated from PDF SQM 18.81 nearby
        (35.6993, 139.4107, "Tachikawa",   18.60),
        (35.6598, 139.3188, "Hachioji",    18.60),
        (35.4385, 139.3653, "Atsugi",      18.60),
        (35.9264, 139.4841, "Kawagoe",     19.10),
        (35.2815, 139.6695, "Yokosuka",    19.10),
        (35.2700, 139.6700, "Yokohama-S",  18.25),  # calibrated SQM 19.15 (Totsuka/Yokosuka)
        (35.6562, 138.5692, "Kofu",        19.80),
        (35.2682, 139.1634, "Odawara",     19.75),
        (36.3278, 139.0110, "Takasaki",    19.50),
        # ── Kansai mega-region ─────────────────────────────────────────────────
        (34.6937, 135.5023, "Osaka",       17.60),
        (34.6843, 135.8068, "Nara",        19.20),
        (34.6901, 135.1956, "Kobe",        18.50),
        (35.0116, 135.7681, "Kyoto",       18.70),
        (35.1815, 136.9066, "Nagoya",      17.80),
        # ── Other major cities ─────────────────────────────────────────────────
        (34.7650, 137.3923, "Toyohashi",   19.40),
        (35.4128, 136.7586, "Gifu",        19.30),
        (43.0621, 141.3544, "Sapporo",     18.50),
        (33.5904, 130.4017, "Fukuoka",     18.50),
        (33.8834, 130.8751, "Kitakyushu",  18.80),
        (38.2682, 140.8694, "Sendai",      19.20),
        (34.6567, 133.9207, "Okayama",     19.20),
        (34.4875, 133.3742, "Fukuyama",    19.70),
        (34.3853, 132.4553, "Hiroshima",   19.20),
        (34.8152, 134.6812, "Himeji",      19.30),
        (34.3380, 134.0495, "Takamatsu",   19.60),
        (34.6551, 133.9195, "Okayama",     19.80),
        (43.7706, 142.3650, "Asahikawa",   20.30),
        (37.9161, 139.0364, "Niigata",     19.50),
        (36.5613, 136.6562, "Kanazawa",    19.40),
        (36.6953, 137.2113, "Toyama",      19.50),
        (36.6485, 138.1949, "Nagano",      20.05),
        (36.0627, 136.2177, "Fukui",       19.65),
        (34.9769, 138.3831, "Shizuoka",    19.40),
        (34.7108, 137.7262, "Hamamatsu",   19.10),
        (36.2380, 137.9720, "Matsumoto",   20.43),  # calibrated SQM 20.43
        (32.7898, 130.7417, "Kumamoto",    19.50),
        (31.5966, 130.5571, "Kagoshima",   19.50),
        (33.8395, 132.7657, "Matsuyama",   20.10),
        (33.2375, 131.6101, "Oita",        19.40),
        (34.0657, 134.5590, "Tokushima",   20.30),
        (34.3400, 134.0434, "Takamatsu",   20.30),
        (33.5597, 133.5311, "Kochi-c",     20.30),
        (36.3898, 139.0634, "Maebashi",    19.50),
        (36.5550, 139.8829, "Utsunomiya",  19.50),
        (37.3983, 140.3870, "Koriyama",    19.50),
        (37.7500, 140.4677, "Fukushima-c", 20.10),
        (39.7186, 140.1023, "Akita-c",     20.10),
        (40.8244, 140.7400, "Aomori-c",    20.30),
        (26.2124, 127.6792, "Naha",        19.50),

        # ── Hokkaido ──────────────────────────────────────────────────────────
        (42.9849, 144.3814, "Kushiro",      20.40),
        (44.0206, 144.2730, "Abashiri",     20.60),
        (45.4156, 141.6731, "Wakkanai",     20.80),
        (42.3172, 140.9738, "Muroran",      19.60),
        (42.5510, 141.3550, "Tomakomai",    19.40),
        (42.9238, 143.1968, "Obihiro",      20.20),
        (43.8031, 143.8958, "Kitami",       20.40),
        (41.7687, 140.7288, "Hakodate",     19.60),

        # ── Tohoku ────────────────────────────────────────────────────────────
        (40.5123, 141.4880, "Hachinohe",    19.90),
        (39.7036, 141.1527, "Morioka",      20.10),
        (39.6411, 141.9571, "Miyako",       20.50),
        (39.3150, 141.1167, "Hanamaki",     20.20),
        (38.2554, 140.8777, "Natori",       19.40),
        (38.4342, 141.3028, "Ishinomaki",   19.80),
        (38.9081, 139.8365, "Sakata",       20.20),
        (38.9140, 139.8500, "Tsuruoka",     20.20),
        (37.4947, 139.9297, "Aizuwakamatsu",20.30),
        (37.0505, 140.8877, "Iwaki",        19.70),

        # ── Ibaraki ───────────────────────────────────────────────────────────
        (36.3418, 140.4468, "Mito",         19.50),
        (36.0835, 140.0764, "Tsukuba",      19.20),
        (36.3966, 140.5348, "Hitachi",      19.50),
        (35.9654, 140.6448, "Kashima",      19.60),
        (36.1812, 139.9930, "Koga",         19.30),

        # ── Tochigi ───────────────────────────────────────────────────────────
        (36.5658, 139.8836, "Kanuma",       19.70),
        (36.8717, 139.9959, "Nasu-Shiobara",20.10),
        (36.3140, 139.8000, "Oyama",        19.30),

        # ── Gunma ─────────────────────────────────────────────────────────────
        (36.3219, 139.0033, "Isesaki",      19.30),
        (36.2916, 139.3753, "Ota",          19.20),
        (36.3380, 139.1970, "Kiryu",        19.60),

        # ── Saitama ───────────────────────────────────────────────────────────
        (35.9756, 139.7528, "Kasukabe",     18.80),
        (35.8303, 139.8057, "Koshigaya",    18.60),
        (35.9917, 139.0858, "Chichibu",     20.30),
        (35.8569, 139.6489, "Kawaguchi",    18.20),

        # ── Chiba ─────────────────────────────────────────────────────────────
        (35.7345, 140.8266, "Choshi",       19.60),
        (35.6047, 140.1233, "Funabashi",    18.10),
        (35.7876, 140.3186, "Narita",       19.10),
        (35.7204, 140.1024, "Matsudo",      18.20),
        (35.4979, 140.1141, "Ichihara",     18.70),

        # ── Tokyo Metro ───────────────────────────────────────────────────────
        (35.7289, 139.7100, "Ikebukuro",    17.30),
        (35.6938, 139.7034, "Shinjuku",     17.20),
        (35.6580, 139.7016, "Shibuya",      17.20),
        (35.7138, 139.7772, "Ueno",         17.40),
        (35.6812, 139.7671, "Tokyo-Sta",    17.20),

        # ── Kanagawa ──────────────────────────────────────────────────────────
        (35.3358, 139.3496, "Hiratsuka",    18.90),
        (35.3192, 139.5467, "Kamakura",     19.10),
        (35.2646, 139.1521, "Hakone",       20.30),
        (35.2836, 139.6722, "Miura",        19.40),

        # ── Yamanashi ─────────────────────────────────────────────────────────
        (35.6639, 138.5684, "Kai",          19.80),
        (35.4875, 138.8078, "Fujiyoshida",  20.20),
        (35.5500, 138.9000, "Yamanakako",   20.60),

        # ── Nagano ────────────────────────────────────────────────────────────
        (36.6513, 138.1810, "Suzaka",       20.20),
        (36.3134, 138.5968, "Saku",         20.60),
        (36.2140, 138.2520, "Komoro",       20.50),
        (35.5147, 137.8218, "Iida",         20.30),
        (35.7286, 137.9537, "Ina",          20.40),

        # ── Niigata ───────────────────────────────────────────────────────────
        (37.4464, 138.8512, "Nagaoka",      19.90),
        (37.1483, 138.2364, "Joetsu",       20.10),
        (38.0603, 138.4376, "Sado",         20.80),

        # ── Hokuriku ──────────────────────────────────────────────────────────
        (36.7500, 137.0167, "Takaoka",      19.60),
        (36.0652, 136.2216, "Sabae",        19.60),
        (36.4026, 136.4508, "Komatsu",      19.60),

        # ── Tokai ─────────────────────────────────────────────────────────────
        (35.4233, 136.7607, "Ogaki",        19.30),
        (34.7303, 136.5086, "Tsu",          19.50),
        (34.7180, 137.8515, "Iwata",        19.20),
        (34.7687, 137.9980, "Kakegawa",     19.40),
        (35.0956, 138.8635, "Numazu",       19.40),
        (35.1223, 138.9185, "Mishima",      19.40),

        # ── Kansai ────────────────────────────────────────────────────────────
        (34.6851, 135.8048, "Tenri",        19.50),
        (34.5733, 135.4828, "Sakai",        18.10),
        (34.8164, 135.5683, "Takatsuki",    18.50),
        (34.6930, 135.1940, "Akashi",       18.70),
        (34.2305, 135.1708, "Wakayama",     19.50),

        # ── Chugoku ───────────────────────────────────────────────────────────
        (35.4723, 133.0505, "Matsue",       20.20),
        (35.4281, 133.3309, "Yonago",       20.10),
        (35.5011, 134.2351, "Tottori",      20.20),
        (34.1785, 131.4737, "Yamaguchi",    20.20),
        (33.9578, 130.9414, "Shimonoseki",  19.40),

        # ── Shikoku ───────────────────────────────────────────────────────────
        (33.9196, 133.1810, "Niihama",      19.90),
        (33.8416, 132.7661, "Iyo",          20.10),
        (33.5624, 133.5373, "Nankoku",      20.20),
        (33.3636, 134.1520, "Muroto",       20.80),

        # ── Kyushu ────────────────────────────────────────────────────────────
        (32.7448, 129.8737, "Nagasaki",     19.50),
        (33.1799, 129.7150, "Sasebo",       19.80),
        (32.7503, 129.8780, "Nagasaki-C",   19.50),
        (31.9111, 131.4239, "Miyazaki",     19.60),
        (32.5833, 131.6667, "Nobeoka",      20.00),
        (31.7196, 131.0616, "Kobayashi",    20.40),
        (32.0686, 131.6514, "Hyuga",        20.00),
        (33.2635, 130.3009, "Karatsu",      19.80),
        (32.0134, 130.2110, "Izumi",        20.20),
        (31.3783, 130.8528, "Kanoya",       20.00),

        # ── Okinawa ───────────────────────────────────────────────────────────
        (26.3344, 127.8056, "Okinawa-C",    19.20),
        (26.2122, 127.6873, "Naha-Airport", 19.30),
        (24.3448, 124.1572, "Ishigaki",     20.80),
        (24.8056, 125.2811, "Miyakojima",   20.90),

        # ── 100 địa điểm bổ sung
        (43.7680, 142.3650, "Asahikawa",        20.40),
        (42.5220, 140.9700, "Noboribetsu",      20.20),
        (42.9240, 143.1970, "Obihiro",          20.30),
        (43.2000, 145.5800, "Nemuro",           20.70),
        (44.3300, 142.2300, "Nayoro",           20.50),
        (40.5900, 141.5000, "Misawa",           19.80),
        (40.6200, 140.4800, "Hirosaki",         20.00),
        (39.9500, 141.1300, "Kitakami",         20.10),
        (39.6800, 141.9000, "Kamaishi",         20.30),
        (38.2100, 140.8500, "Sendai-S",         19.50),
        (38.0000, 140.4500, "Yamagata",         19.80),
        (38.4500, 140.2500, "Shinjo",           20.30),
        (37.4000, 140.3800, "Koriyama",         19.60),
        (37.0500, 140.8800, "Iwaki-N",          19.90),
        (36.9500, 140.3500, "Shirakawa",        20.20),
        (36.5600, 139.8800, "Utsunomiya",       19.60),
        (36.4500, 139.8500, "Nikko",            20.40),
        (36.3500, 140.4500, "Mito",             19.50),
        (36.0000, 140.1000, "Tsuchiura",        19.30),
        (36.2000, 139.0000, "Takasaki",         19.40),
        (36.6500, 138.8500, "Numata",           20.50),
        (36.0500, 139.4000, "Kumagaya",         19.10),
        (35.9500, 139.7500, "Kasukabe",         18.80),
        (35.8500, 139.6500, "Urawa",            18.50),
        (35.7000, 139.9000, "Ichikawa",         18.00),
        (35.6000, 140.1200, "Chiba-C",          18.20),
        (35.5500, 140.1500, "Kisarazu",         19.00),
        (35.2500, 139.9000, "Tateyama",         19.80),
        (35.7800, 140.3500, "Narita-C",         19.20),
        (35.7500, 140.8000, "Choshi-C",         19.70),
        (35.6800, 139.7000, "Shinjuku-W",       17.10),
        (35.6500, 139.5000, "Chofu",            18.20),
        (35.7500, 139.4000, "Tokorozawa",       18.30),
        (35.5000, 139.4000, "Yamato",           18.70),
        (35.3500, 139.3500, "Hiratsuka",        19.00),
        (35.3000, 139.5500, "Kamakura-C",       19.20),
        (35.2500, 139.1500, "Odawara",          19.60),
        (35.2000, 139.0500, "Yugawara",         20.00),
        (35.1500, 138.6500, "Fuji",             19.50),
        (34.9800, 138.3800, "Shizuoka-C",       19.40),
        (34.7200, 137.7500, "Hamamatsu-C",      19.20),
        (35.6500, 138.5500, "Kofu-C",           19.90),
        (36.2500, 137.9500, "Matsumoto-C",      20.50),
        (36.6500, 138.1800, "Nagano-C",         20.10),
        (36.7500, 137.2000, "Toyama-C",         19.60),
        (36.5500, 136.6500, "Kanazawa-C",       19.50),
        (36.0500, 136.2000, "Fukui-C",          19.70),
        (35.1500, 136.9000, "Nagoya-C",         17.90),
        (35.4000, 136.7500, "Gifu-C",           19.40),
        (34.7500, 137.4000, "Toyohashi-C",      19.50),
        (34.6900, 135.5000, "Osaka-C",          17.70),
        (34.5800, 135.4800, "Sakai-C",          18.20),
        (34.8200, 135.5700, "Takatsuki-C",      18.60),
        (34.6800, 135.8000, "Nara-C",           19.30),
        (35.0000, 135.7500, "Kyoto-C",          18.80),
        (34.6900, 135.1800, "Kobe-C",           18.60),
        (34.6500, 133.9200, "Okayama-C",        19.30),
        (34.4800, 133.3800, "Fukuyama-C",       19.80),
        (34.3800, 132.4500, "Hiroshima-C",      19.30),
        (34.1800, 131.4700, "Yamaguchi-C",      20.30),
        (33.9500, 130.9500, "Shimonoseki-C",    19.50),
        (35.4700, 133.0500, "Matsue-C",         20.30),
        (35.5000, 134.2300, "Tottori-C",        20.30),
        (34.3400, 134.0500, "Takamatsu-C",      20.40),
        (34.0600, 134.5500, "Tokushima-C",      20.40),
        (33.8400, 132.7500, "Matsuyama-C",      20.20),
        (33.5600, 133.5300, "Kochi-C",          20.40),
        (33.5900, 130.4000, "Fukuoka-C",        18.60),
        (33.8800, 130.8700, "Kitakyushu-C",     18.90),
        (33.2500, 130.3000, "Saga-C",           19.90),
        (32.7500, 129.8800, "Nagasaki-C",       19.60),
        (32.8000, 130.7300, "Kumamoto-C",       19.60),
        (33.2400, 131.6000, "Oita-C",           19.50),
        (31.9000, 131.4200, "Miyazaki-C",       19.70),
        (31.6000, 130.5500, "Kagoshima-C",      19.60),
        (26.2100, 127.6800, "Naha-C",           19.60),
        (24.3500, 124.1500, "Ishigaki-C",       20.90),
        (43.8500, 144.1500, "Kitami-C",         20.50),
        (43.3000, 142.8000, "Furano",           20.60),
        (42.8000, 141.7000, "Chitose",          19.80),
        (40.8200, 140.7500, "Aomori-C",         20.40),
        (39.7000, 140.1000, "Akita-C",          20.20),
        (38.7500, 140.7000, "Naruko",           20.50),
        (38.2500, 141.0000, "Shiogama",         19.50),
        (37.7500, 140.4500, "Fukushima-C",      20.20),
        (36.8000, 139.9900, "Nasushiobara-C",   20.20),
        (36.3500, 139.0600, "Maebashi-C",       19.60),
        (36.3000, 139.1900, "Kiryu-C",          19.70),
        (36.0000, 139.5000, "Kuki",             19.00),
        (35.9000, 139.4000, "Kawagoe-C",        18.80),
        (35.7500, 140.1000, "Matsudo-C",        18.30),
        (35.7000, 139.7800, "Ueno-C",           17.50),
        (35.6500, 139.7000, "Shibuya-C",        17.30),
        (35.3500, 139.5500, "Fujisawa",         18.90),
        (35.2500, 139.1500, "Hakone-C",         20.40),
        (36.6500, 138.1800, "Suzaka-C",         20.30),
        (36.3000, 138.6000, "Saku-C",           20.70),
        (36.8500, 138.2500, "Myoko",            20.60),
        (36.7500, 137.0000, "Takaoka-C",        19.70),
        (34.6900, 135.1900, "Akashi-C",         18.80),
    ]

    sqm_est = 22.30  # start pristine, find most polluted influence
    for _clat, _clon, _cname, _csqm in _CITIES:
        _d = _km(lat, lon, _clat, _clon)
        _sqm_here = _csqm + _get_delta(_d)
        sqm_est = min(sqm_est, _sqm_here)

    sqm_est = max(17.5, min(22.3, round(sqm_est, 2)))

    # Convert SQM → Bortle class (dùng chung bảng với _sqm_to_bortle ở trên)
    bc = _sqm_to_bortle(sqm_est)

    return bc, sqm_est

# ── WEATHER FETCH ─────────────────────────────────────────────────────────────
# Các endpoint fallback theo thứ tự ưu tiên:
#   1. Primary: JMA MSM + ECMWF — đầy đủ nhất
#   2. Fallback A: chỉ ECMWF (bỏ JMA) — nhẹ hơn, không phụ thuộc Japan server
#   3. Fallback B: chỉ JMA MSM — khi ECMWF lỗi
_FIELDS = "cloud_cover,cloud_cover_low,cloud_cover_mid,cloud_cover_high,relative_humidity_2m,wind_speed_10m,temperature_2m,precipitation"
_ENDPOINTS = [
    # (label, url_suffix)
    ("full",     f"&hourly={_FIELDS}&models=jma_msm,ecmwf_ifs025&wind_speed_unit=ms&timezone=auto&forecast_days=8"),
    ("no_jma",   f"&hourly={_FIELDS}&models=ecmwf_ifs025&wind_speed_unit=ms&timezone=auto&forecast_days=8"),
    ("jma_only", f"&hourly={_FIELDS}&models=jma_msm&wind_speed_unit=ms&timezone=auto&forecast_days=8"),
]

@st.cache_resource
def _wx_prefetch_store():
    """Kho dùng chung giữa các lần rerun: data = kết quả đã tải sẵn, at = thời điểm tải (epoch giây)."""
    return {"data": {}, "at": {}}

@st.cache_resource
def _wx_sum_store():
    """Tóm tắt đêm nay của từng địa điểm cho menu vùng miền trên map: {"lat,lon": [nhiệt độ, %mây, tình trạng]}."""
    return {}

def _wx_tonight_summary(hourly, utc_off):
    """[nhiệt độ ~21h, % mây trung bình 18:00→06:00, 'clear|partly|cloudy|rain|snow'] hoặc None nếu thiếu dữ liệu."""
    try:
        times = hourly.get("time") or []
        if not times:
            return None
        pos = {t: i for i, t in enumerate(times)}
        now_loc = datetime.utcnow() + timedelta(seconds=utc_off)
        base = now_loc - timedelta(days=1) if now_loc.hour < 6 else now_loc
        d0, d1 = base.strftime("%Y-%m-%d"), (base + timedelta(days=1)).strftime("%Y-%m-%d")
        slots = [f"{d0}T{h:02d}:00" for h in range(18, 24)] + [f"{d1}T{h:02d}:00" for h in range(0, 7)]
        idxs = [pos[s] for s in slots if s in pos]
        if not idxs:
            return None
        cl = [get_val_blended(hourly, "cloud_cover", i, 12.0)[0] for i in idxs]
        pr = sum(get_val_blended(hourly, "precipitation", i, 12.0)[0] for i in idxs)
        _inow = pos.get(now_loc.strftime("%Y-%m-%dT%H:00"), idxs[0])
        tp = get_val_blended(hourly, "temperature_2m", _inow, 1.0)[0]
        cloud = sum(cl) / len(cl)
        cond = ("snow" if (pr >= 0.3 and tp <= 1.5) else "rain" if pr >= 0.3 else
                "clear" if cloud <= 25 else "partly" if cloud <= 65 else "cloudy")
        return [int(round(tp)), int(round(cloud)), cond]
    except Exception:
        return None

def _wx_prefetch(coords, workers=8):
    """Tải song song thời tiết cho nhiều toạ độ (chỉ requests thuần, không đụng streamlit trong thread).
    Kết quả để trong kho; _fetch_weather_raw (có cache) sẽ lấy ra dùng -> cache vẫn ghi ở thread chính."""
    import time as _t
    from concurrent.futures import ThreadPoolExecutor
    store = _wx_prefetch_store()
    now = _t.time()
    todo = [c for c in dict.fromkeys(coords) if now - store["at"].get(c, 0) > 3300]
    if not todo:
        return
    def one(c):
        try:
            return c, _fetch_weather_raw_impl(c[0], c[1])
        except Exception:
            return c, None
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for c, res in ex.map(one, todo):
            if res and res[2] != "offline":      # lỗi thì để _fetch_weather_raw tự thử lại
                store["data"][c] = res
                store["at"][c] = now
            _sm = _wx_tonight_summary(res[0], res[1]) if res else None
            if _sm:
                _wx_sum_store()[f"{c[0]:.4f},{c[1]:.4f}"] = _sm

# Cache thủ công (thay @st.cache_data): chỉ giữ LÂU (1 giờ) kết quả ĐẦY ĐỦ model; kết quả thiếu model / offline chỉ giữ 90 giây
# → lỗi tạm thời (429...) không bị "dính" cả giờ với một số địa điểm.
_WX_RAW_CACHE = {}   # (lat, lon) -> (thời điểm, kết quả, đầy đủ model?)
def _fetch_weather_raw(lat, lon):
    now = time.time()
    ent = _WX_RAW_CACHE.get((lat, lon))
    if ent and ((ent[2] and now - ent[0] <= 3600) or (not ent[2] and now - ent[0] <= 90)):
        return ent[1]
    _st = _wx_prefetch_store()
    pre = _st["data"].pop((lat, lon), None)
    if pre is not None and len(pre[0].get("time", [])) >= 190 and time.time() - _st["at"].get((lat, lon), 0) <= 3300:   # dữ liệu prefetch cũ → bỏ, tải lại
        _WX_RAW_CACHE[(lat, lon)] = (time.time(), pre, pre[2] == "full")
        return pre
    res = _fetch_weather_raw_impl(lat, lon)
    good = (res[2] == "full" and bool(res[0]))
    if not good and ent and ent[2] and now - ent[0] <= 6 * 3600:   # API đang quá tải (429/lỗi): dữ liệu đầy đủ cũ (≤6 giờ) tốt hơn dữ liệu thiếu model
        return ent[1]
    _WX_RAW_CACHE[(lat, lon)] = (now, res, good)
    return res


def _fetch_weather_raw_impl(lat, lon):
    """Raw API fetch với retry + multi-endpoint fallback.
    Returns (hourly_dict, utc_offset_seconds, endpoint_used_label, last_error)"""
    import time as _time
    base = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
    headers = {"User-Agent": "Mozilla/5.0 (AstroMapPro/7.0)"}
    last_error = None
    for ep_label, ep_suffix in _ENDPOINTS:
        url = base + ep_suffix
        for attempt in range(3):   # 3 lần thử mỗi endpoint (network có thể chập chờn)
            try:
                # Multi-model request (full/no_jma) nặng hơn, cần timeout dài hơn
                _timeout = 12 if ep_label == "full" else 8
                res = requests.get(url, headers=headers, timeout=_timeout)
                if res.status_code == 200:
                    j = res.json()
                    hrly = j.get("hourly", {})
                    _sfx = {"no_jma": "_ecmwf_ifs025", "jma_only": "_jma_msm"}.get(ep_label)
                    if _sfx:   # request 1 model → key không có hậu tố model; thêm vào cho thống nhất với phần còn lại
                        hrly = {(k if (k == "time" or k.endswith(_sfx)) else k + _sfx): v for k, v in hrly.items()}
                    return hrly, j.get("utc_offset_seconds", 32400), ep_label, None
                # 5xx = server lỗi → thử endpoint tiếp theo ngay
                last_error = f"HTTP {res.status_code}"
                if res.status_code == 429:      # quá giới hạn tần suất: chờ một chút rồi thử lại (thử ngay chỉ làm tệ hơn)
                    _time.sleep(1.5 * (attempt + 1))
                    continue
                if res.status_code >= 500:
                    break
            except requests.exceptions.Timeout:
                last_error = "timeout"
                # timeout → thử lại
            except requests.exceptions.ConnectionError as e:
                last_error = f"connection_error: {e.__class__.__name__}"
                _time.sleep(0.5 * (attempt + 1))  # backoff rồi thử lại — có thể chỉ là lỗi mạng tạm thời
                continue
            except Exception as e:
                last_error = f"{e.__class__.__name__}: {e}"
                break  # lỗi khác → chuyển endpoint ngay
    return {}, 32400, "offline", last_error

def fetch_weather_7days(lat, lon, source="JMA"):
    """Wrapper giữ nguyên interface cũ — delegate sang cached raw fetch."""
    hourly, utc_offset, ep_label, last_error = _fetch_weather_raw(lat, lon)
    return hourly, source, utc_offset, ep_label, last_error

# ── WARM-UP NỀN: tải sẵn thời tiết cho toàn bộ địa điểm (bấm sao → có data ngay, không chờ API) ──
# Chạy 1 lần / process server trong thread nền (daemon). Bắt đầu sau 15s để không tranh băng thông
# với lần mở trang đầu tiên. Dữ liệu vào kho _wx_prefetch_store() → _fetch_weather_raw() tự lấy ra dùng.
# Làm mới mỗi ~50 phút (~100 request/giờ tới Open-Meteo, vẫn trong hạn mức miễn phí).
@st.cache_resource
def _start_wx_warmup():
    import threading
    store = _wx_prefetch_store()                       # lấy ở main thread, truyền vào thread nền
    _sum = _wx_sum_store()
    if store.get("_wt"):
        return store["_wt"]
    coords = list(dict.fromkeys(tuple(c[:2]) for c in LOCATION_DATABASE.values()))
    def _run():
        import time as _t
        from concurrent.futures import ThreadPoolExecutor
        _t.sleep(2)
        while True:
            now = _t.time()
            todo = [c for c in coords if now - store["at"].get(c, 0) > 3000]
            def one(c):
                try:
                    return c, _fetch_weather_raw_impl(c[0], c[1])
                except Exception:
                    return c, None
            try:
                with ThreadPoolExecutor(max_workers=3) as ex:
                    for c, res in ex.map(one, todo):
                        if res and res[2] != "offline":
                            store["data"][c] = res
                            store["at"][c] = _t.time()
                            _sm = _wx_tonight_summary(res[0], res[1]) if res else None
                            if _sm:
                                _sum[f"{c[0]:.4f},{c[1]:.4f}"] = _sm
            except Exception:
                pass
            _t.sleep(600)
    th = threading.Thread(target=_run, daemon=True, name="wx-warmup")
    try:
        from streamlit.runtime.scriptrunner import add_script_run_ctx
        add_script_run_ctx(th)
    except Exception:
        pass
    th.start()
    store["_wt"] = th
    return th

_start_wx_warmup()

@st.cache_resource
def _start_wx_quick_summary():
    """Tải NHANH tóm tắt thời tiết đêm nay cho toàn bộ địa điểm (gộp nhiều tọa độ / 1 request) → icon menu hiện đủ sau vài giây."""
    import threading
    _sum = _wx_sum_store()
    coords = list(dict.fromkeys(tuple(c[:2]) for c in LOCATION_DATABASE.values()))
    def _one(obj):
        try:
            h = obj.get("hourly") or {}
            times = h.get("time") or []
            off = int(obj.get("utc_offset_seconds") or 0)
            now_loc = datetime.utcnow() + timedelta(seconds=off)
            base = now_loc - timedelta(days=1) if now_loc.hour < 6 else now_loc
            d0, d1 = base.strftime("%Y-%m-%d"), (base + timedelta(days=1)).strftime("%Y-%m-%d")
            pos = {t: i for i, t in enumerate(times)}
            slots = [f"{d0}T{k:02d}:00" for k in range(18, 24)] + [f"{d1}T{k:02d}:00" for k in range(0, 7)]
            idx = [pos[x] for x in slots if x in pos]
            if not idx:
                return None
            cl = [h["cloud_cover"][i] for i in idx if h["cloud_cover"][i] is not None]
            pr = sum((h["precipitation"][i] or 0) for i in idx)
            tp = h["temperature_2m"][pos.get(now_loc.strftime("%Y-%m-%dT%H:00"), idx[0])]
            if not cl or tp is None:
                return None
            cloud = sum(cl) / len(cl)
            cond = ("snow" if (pr >= 0.3 and tp <= 1.5) else "rain" if pr >= 0.3 else
                    "clear" if cloud <= 25 else "partly" if cloud <= 65 else "cloudy")
            return [int(round(tp)), int(round(cloud)), cond]
        except Exception:
            return None
    def _run():
        import time as _t
        while True:
            for i in range(0, len(coords), 40):
                chunk = coords[i:i + 40]
                url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(f"{c[0]}" for c in chunk)
                       + "&longitude=" + ",".join(f"{c[1]}" for c in chunk)
                       + "&hourly=temperature_2m,cloud_cover,precipitation&forecast_days=3&timezone=auto")
                for attempt in range(3):
                    try:
                        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0 (AstroMapPro/7.0)"})
                        if r.status_code != 200:
                            _t.sleep(2 + attempt * 3)
                            continue
                        js = r.json()
                        objs = js if isinstance(js, list) else [js]
                        for c, o in zip(chunk, objs):
                            sm = _one(o)
                            if sm:
                                _sum[f"{c[0]:.4f},{c[1]:.4f}"] = sm
                        break
                    except Exception:
                        _t.sleep(2 + attempt * 3)
            _t.sleep(1800)
    th = threading.Thread(target=_run, daemon=True, name="wx-quick")
    try:
        from streamlit.runtime.scriptrunner import add_script_run_ctx
        add_script_run_ctx(th)
    except Exception:
        pass
    th.start()
    return th

_start_wx_quick_summary()

def get_val(hourly, field, idx, prefer_jma=True):
    """
    Extract a single numeric value for a field at index idx.
    If prefer_jma: try _jma_msm first, fallback to _ecmwf_ifs025.
    Else: try _ecmwf_ifs025 first, fallback to _jma_msm.
    Also tries bare key as last resort.
    Returns (float_value, source_used: 'JMA'|'ECMWF'|None)
    """
    order = ["_jma_msm", "_ecmwf_ifs025"] if prefer_jma else ["_ecmwf_ifs025", "_jma_msm"]
    labels = ["JMA", "ECMWF"] if prefer_jma else ["ECMWF", "JMA"]
    for suffix, label in zip(order, labels):
        lst = hourly.get(f"{field}{suffix}", [])
        if idx < len(lst) and lst[idx] is not None:
            return float(lst[idx]), label
    # bare key fallback
    lst = hourly.get(field, [])
    if idx < len(lst) and lst[idx] is not None:
        return float(lst[idx]), "?"
    return 0.0, None

def _get_raw(hourly, field, suffix, idx):
    """Get raw value for a specific model suffix. Returns None if missing."""
    lst = hourly.get(f"{field}{suffix}", [])
    if idx < len(lst) and lst[idx] is not None:
        return float(lst[idx])
    return None

# ── BLEND JMA + ECMWF theo SỐ GIỜ DỰ BÁO CÒN LẠI (lead time), không theo "ngày" ──────────
#   lead ≤ 39h : JMA MSM 0.70 / ECMWF 0.30  (MSM 5 km đang ở vùng chính xác nhất)
#   39h → 78h  : trọng số JMA giảm tuyến tính 0.70 → 0 (làm mượt, không nhảy bậc)
#   ≥ 78h      : ECMWF 100% (MSM hết dữ liệu; thiếu model nào thì tự chuẩn hóa lại)
_BLEND_JMA_W0   = 0.70
_BLEND_RAMP_START_H = 39.0
_BLEND_RAMP_END_H   = 78.0
_SPREAD_WARN_PCT    = 40.0   # |JMA − ECMWF| mây > 40% → cờ ⚠ "models disagree"

def _jma_weight(lead_h):
    if lead_h is None or lead_h <= _BLEND_RAMP_START_H:
        return _BLEND_JMA_W0
    if lead_h >= _BLEND_RAMP_END_H:
        return 0.0
    return _BLEND_JMA_W0 * (_BLEND_RAMP_END_H - lead_h) / (_BLEND_RAMP_END_H - _BLEND_RAMP_START_H)

def get_val_blended(hourly, field, idx, lead_h):
    """
    Weighted blend of JMA MSM + ECMWF theo lead_h (số giờ từ bây giờ tới slot; xem _jma_weight).
    Re-normalises weights if any model has missing data (vd. MSM hết dữ liệu → 100% ECMWF).
    Returns (float_value, label_string)
    """
    jma   = _get_raw(hourly, field, "_jma_msm",      idx)
    ecmwf = _get_raw(hourly, field, "_ecmwf_ifs025",  idx)

    wj = _jma_weight(lead_h)
    weights = {"jma": wj, "ecmwf": 1.0 - wj}

    vals  = {"jma": jma, "ecmwf": ecmwf}
    avail = {k: v for k, v in vals.items() if v is not None}
    if not avail:
        return 0.0, None

    total_w = sum(weights[k] for k in avail)
    if total_w <= 0:   # vd. wj=0 nhưng chỉ còn JMA → dùng JMA
        blended = sum(avail.values()) / len(avail)
    else:
        blended = sum(weights[k] * v for k, v in avail.items()) / total_w
    return round(blended, 1), "Blend"

def _cloud_spread(hourly, idx):
    """|JMA − ECMWF| của cloud_cover tại idx (None nếu thiếu 1 trong 2 model)."""
    j = _get_raw(hourly, "cloud_cover", "_jma_msm", idx)
    e = _get_raw(hourly, "cloud_cover", "_ecmwf_ifs025", idx)
    if j is None or e is None:
        return None
    return abs(j - e)

# ── COMPUTED STATE ────────────────────────────────────────────────────────────
bortle_class, sqm_val = calculate_accurate_bortle(st.session_state.lat, st.session_state.lon)
ra_val, dec_val = calculate_zenith_ra_dec(st.session_state.lat, st.session_state.lon)

JST = timezone(timedelta(hours=9))

# ── Night-start offset ─────────────────────────────────────────────────────────
# A "night" runs 18:00 → 06:00 next day.
# If current JST time is 00:00–17:59 we are still inside last-night's second half
# (00:00–06:00 already passed, 18:00 tonight is the NEXT upcoming block).
# So: if hour < 18, "night 0" = today's evening (18:00 today → 06:00 tomorrow),
#     which means we base target_date on today's date.
# The past-data problem (18:00-23:59 gone after midnight): we fix it by
# skipping slots that are in the past when rendering the table.
_now_jst        = datetime.now(JST)
# If 00:00~05:59 → we're still in the previous night (18:00 yesterday → 06:00 today)
# so shift base back 1 day to keep tonight's 00:00~06:00 slots visible
if _now_jst.hour < 6:
    _night_base_jst = _now_jst - timedelta(days=1)
else:
    _night_base_jst = _now_jst
# date_options i=0 → tonight (18:00 of _night_base_jst)
_jp_wd = ["月", "火", "水", "木", "金", "土", "日"]
def _jp_date(d, suffix):
    return f"{d.month}月{d.day}日{suffix}({_jp_wd[d.weekday()]})"
date_options = [
    f"{_jp_date(_night_base_jst+timedelta(days=i), '夜')} → {_jp_date(_night_base_jst+timedelta(days=i+1), '朝')}"
    for i in range(7)
]

# ── 7 nút chọn ngày: nhãn + màu chữ (T2–T6 trắng, T7 vàng, CN & ngày lễ đỏ) ────────
from datetime import date as _dt_date

@functools.lru_cache(maxsize=16)
def _jp_holidays(year):
    """Ngày lễ quốc gia Nhật (国民の祝日) của một năm, gồm 振替休日 và 国民の休日. Chính xác cho 2020–2099."""
    hol = set()
    def nth_monday(month, n):
        d = _dt_date(year, month, 1)
        d += timedelta(days=(7 - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)
    for m, dd in [(1, 1), (2, 11), (2, 23), (4, 29), (5, 3), (5, 4), (5, 5), (8, 11), (11, 3), (11, 23)]:
        hol.add(_dt_date(year, m, dd))
    hol.update([nth_monday(1, 2), nth_monday(7, 3), nth_monday(9, 3), nth_monday(10, 2)])   # 成人/海/敬老/スポーツ
    k = year - 1980
    hol.add(_dt_date(year, 3, int(20.8431 + 0.242194 * k - k // 4)))      # 春分の日
    hol.add(_dt_date(year, 9, int(23.2488 + 0.242194 * k - k // 4)))      # 秋分の日
    for d in sorted(hol):                                                  # 振替休日: lễ rơi vào CN → ngày kế tiếp chưa là lễ
        if d.weekday() == 6:
            x = d + timedelta(days=1)
            while x in hol:
                x += timedelta(days=1)
            hol.add(x)
    d = _dt_date(year, 1, 2)                                               # 国民の休日: ngày kẹp giữa hai ngày lễ
    while d.year == year:
        if d not in hol and d.weekday() != 6 and (d - timedelta(days=1)) in hol and (d + timedelta(days=1)) in hol:
            hol.add(d)
        d += timedelta(days=1)
    return frozenset(hol)

_DAYCOL_NORMAL, _DAYCOL_SAT, _DAYCOL_RED = "#f1f5f9", "#facc15", "#f87171"

def _day_btn_color(d):
    if d in _jp_holidays(d.year) or d.weekday() == 6:
        return _DAYCOL_RED
    return _DAYCOL_SAT if d.weekday() == 5 else _DAYCOL_NORMAL

_btn_today = _now_jst.date()
def _day_btn_label(d):
    if d == _btn_today:                          return "今日"
    if d == _btn_today + timedelta(days=1):      return "明日"
    if d < _btn_today:                           return "今夜"      # 00:00–05:59: vẫn đang trong đêm bắt đầu từ hôm qua
    return f"{d.month}月{d.day:02d}日"

_DAY_BTN_DATES  = [_night_base_jst.date() + timedelta(days=i) for i in range(7)]
_DAY_BTN_LABELS = [_day_btn_label(d) for d in _DAY_BTN_DATES]
_DAY_BTN_COLORS = [_day_btn_color(d) for d in _DAY_BTN_DATES]

target_date = (_night_base_jst + timedelta(days=st.session_state.day_offset)).replace(tzinfo=None)
next_date   = target_date + timedelta(days=1)

moon_pct, moon_text = get_moon_phase_percent(target_date)

# Lựa chọn nguồn cũ đã lưu (US (GFS) / Blend có GFS) → chuyển sang Blend JMA&ECMWF
if st.session_state.weather_source in ("US (GFS)", "🔀 Blend (JMA&ECMWF+" + "GFS)", "🔀 Blend (JMA&ECMWF)"):
    st.session_state.weather_source = "🔀 Blend (JMA&ECMWF)"

prefer_jma = (st.session_state.weather_source != "EU (ECMWF)")
use_blend  = (st.session_state.weather_source == "🔀 Blend (JMA&ECMWF)")
use_ecmwf  = (st.session_state.weather_source == "EU (ECMWF)")
# (đoạn tải thời tiết đã được chuyển xuống sau map — xem 'TẢI THỜI TIẾT + BẢNG KẾT QUẢ')

desired_slots = [
    (target_date.year, target_date.month, target_date.day, 18, "18:00", target_date.strftime("%Y-%m-%d")),
    (target_date.year, target_date.month, target_date.day, 19, "19:00", target_date.strftime("%Y-%m-%d")),
    (target_date.year, target_date.month, target_date.day, 20, "20:00", target_date.strftime("%Y-%m-%d")),
    (target_date.year, target_date.month, target_date.day, 21, "21:00", target_date.strftime("%Y-%m-%d")),
    (target_date.year, target_date.month, target_date.day, 22, "22:00", target_date.strftime("%Y-%m-%d")),
    (target_date.year, target_date.month, target_date.day, 23, "23:00", target_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 0,  "00:00", next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 1,  "01:00",    next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 2,  "02:00",    next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 3,  "03:00",    next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 4,  "04:00",    next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 5,  "05:00",    next_date.strftime("%Y-%m-%d")),
    (next_date.year, next_date.month, next_date.day, 6,  "06:00",    next_date.strftime("%Y-%m-%d")),
]

# Always show full night 18:00-06:00 regardless of current time
_full_night_slots = list(desired_slots)
# (past slots kept — table and graph always display 18:00→06:00)

@st.cache_data(ttl=3600, show_spinner=False)
def _build_night_data(lat, lon, slots, hourly_data_frozen, weather_source, loc_utc_offset_h):
    """Cache toàn bộ vòng lặp tính weather table + moon/sun/MW altitudes.
    Key cache = (lat, lon, slots, source) — chỉ recompute khi thực sự đổi ngày/địa điểm/source."""
    # hourly_data_frozen là tuple-of-items để hashable
    hourly = dict(hourly_data_frozen) if hourly_data_frozen else {}

    _prefer_jma = weather_source != "EU (ECMWF)"
    _use_blend  = weather_source == "🔀 Blend (JMA&ECMWF)"
    _use_ecmwf  = weather_source == "EU (ECMWF)"

    # Blend weight tính theo lead time của TỪNG slot (giờ UTC của slot − giờ UTC hiện tại)
    _now_utc = datetime.now(timezone.utc).replace(tzinfo=None)

    out_table  = []
    out_hours  = []
    out_moon   = []
    out_sun    = []
    out_mw     = []
    out_debug  = {"low": 0, "mid": 0, "high": 0, "total": 0}
    out_srcs   = set()

    times_list = hourly.get("time", [])

    for yr, mo, dy, hr_local, label, date_prefix in slots:
        out_hours.append(label)
        out_moon.append(calculate_exact_moon_altitude_ephem(lat, lon, yr, mo, dy, hr_local, loc_utc_offset_h))
        out_sun.append(calculate_exact_sun_altitude_ephem(lat, lon, yr, mo, dy, hr_local, loc_utc_offset_h))
        mw_alt, _ = calculate_milkyway_altitude(lat, lon, yr, mo, dy, hr_local, loc_utc_offset_h)
        out_mw.append(mw_alt)

        if not times_list:
            continue

        target_ts = f"{date_prefix}T{hr_local:02d}:00"
        idx = next((i for i, t in enumerate(times_list) if t.startswith(target_ts)), -1)
        if idx == -1:
            continue

        _lead_h = (datetime(yr, mo, dy, hr_local) - timedelta(hours=loc_utc_offset_h) - _now_utc).total_seconds() / 3600.0
        _spread = None
        if _use_blend:
            _spread = _cloud_spread(hourly, idx)
            avg_cloud, src1 = get_val_blended(hourly, "cloud_cover",          idx, _lead_h)
            low_c,     _    = get_val_blended(hourly, "cloud_cover_low",       idx, _lead_h)
            mid_c,     _    = get_val_blended(hourly, "cloud_cover_mid",       idx, _lead_h)
            high_c,    _    = get_val_blended(hourly, "cloud_cover_high",      idx, _lead_h)
            humid,     _    = get_val_blended(hourly, "relative_humidity_2m",  idx, _lead_h)
            wind_speed,_    = get_val_blended(hourly, "wind_speed_10m",        idx, _lead_h)
            temp_val,  _    = get_val_blended(hourly, "temperature_2m",        idx, _lead_h)
            precip_val,_    = get_val_blended(hourly, "precipitation",         idx, _lead_h)
            if src1: out_srcs.add(src1)
        elif _use_ecmwf:
            avg_cloud  = _get_raw(hourly, "cloud_cover",          "_ecmwf_ifs025", idx) or 0.0
            low_c      = _get_raw(hourly, "cloud_cover_low",       "_ecmwf_ifs025", idx) or 0.0
            mid_c      = _get_raw(hourly, "cloud_cover_mid",       "_ecmwf_ifs025", idx) or 0.0
            high_c     = _get_raw(hourly, "cloud_cover_high",      "_ecmwf_ifs025", idx) or 0.0
            humid      = _get_raw(hourly, "relative_humidity_2m",  "_ecmwf_ifs025", idx) or 0.0
            wind_speed = _get_raw(hourly, "wind_speed_10m",        "_ecmwf_ifs025", idx) or 0.0
            temp_val   = _get_raw(hourly, "temperature_2m",        "_ecmwf_ifs025", idx) or 0.0
            precip_val = _get_raw(hourly, "precipitation",         "_ecmwf_ifs025", idx) or 0.0
            src1 = "ECMWF"
            out_srcs.add("ECMWF")
        else:
            avg_cloud, src1 = get_val(hourly, "cloud_cover",          idx, _prefer_jma)
            low_c,     _    = get_val(hourly, "cloud_cover_low",      idx, _prefer_jma)
            mid_c,     _    = get_val(hourly, "cloud_cover_mid",      idx, _prefer_jma)
            high_c,    _    = get_val(hourly, "cloud_cover_high",     idx, _prefer_jma)
            humid,     _    = get_val(hourly, "relative_humidity_2m", idx, _prefer_jma)
            wind_speed,_    = get_val(hourly, "wind_speed_10m",       idx, _prefer_jma)
            temp_val,  _    = get_val(hourly, "temperature_2m",       idx, _prefer_jma)
            precip_val,_    = get_val(hourly, "precipitation",        idx, _prefer_jma)
            if src1: out_srcs.add(src1)

        if len(out_table) == 0:
            out_debug = {"low": int(low_c), "mid": int(mid_c), "high": int(high_c), "total": int(avg_cloud)}

        score = 100 - avg_cloud
        if score >= 92:   stars = "⭐⭐⭐⭐"; _stars_n = 4
        elif score >= 75: stars = "⭐⭐⭐☆"; _stars_n = 3
        elif score >= 50: stars = "⭐⭐☆☆"; _stars_n = 2
        elif score >= 20: stars = "⭐☆☆☆"; _stars_n = 1
        else:             stars = "☆☆☆☆"; _stars_n = 0

        out_table.append({
            "⏰": label,
            "☁️": f"{int(avg_cloud)}%",
            "💧": f"{int(humid)}%",
            "💨": f"{round(wind_speed,1)}m/s",
            "📸": stars,
            "_stars": _stars_n,
            "_temp": temp_val,
            "_precip": precip_val,
            "_spread": _spread,
        })

    return out_table, out_hours, out_moon, out_sun, out_mw, out_debug, out_srcs

# ── NIPPON KISHOU STAR INDEX → trộn vào cột 📸 của bảng giờ (3 đêm đầu) ───────────────────
# API: GET weather-api-prod.n-kishou.co.jp/get-star-index?lat=&lon=&alt=  → 3 ngày × chỉ số 0–4 theo giờ (18:00–06:00)
_NK_API = "https://weather-api-prod.n-kishou.co.jp/get-star-index"
_NK_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://s.n-kishou.co.jp/",
    "Origin": "https://s.n-kishou.co.jp",
}

@st.cache_data(ttl=3600, show_spinner=False)
def _nk_raw(lat3: float, lon3: float):
    """Danh sách 3 ngày thô từ API (lỗi mạng/HTTP/JSON → raise, cache_data không lưu lỗi)."""
    r = requests.get(_NK_API, params={"lat": lat3, "lon": lon3, "alt": 2}, headers=_NK_HEADERS, timeout=8)
    r.raise_for_status()
    days = r.json()["result_list"]["data"][:3]
    if not days:
        raise ValueError("empty result")
    return days

def _nk_star_fetch(lat3: float, lon3: float):
    """{'YYYY-MM-DDTHH': index 0–4} cho 3 đêm (dùng cho bảng theo giờ)."""
    out = {}
    for d in _nk_raw(lat3, lon3):
        for x in d.get("starlight_index", []):
            out[str(x.get("datetime", ""))[:13]] = max(0, min(4, int(x.get("index") or 0)))
    if not out:
        raise ValueError("empty result")
    return out

def _nk_night_value(lat, lon, d):
    """Điểm Nippon Kishou (0–4) của CẢ ĐÊM bắt đầu vào ngày d tại (lat, lon); không có (ngoài 3 đêm/lỗi) → None."""
    try:
        if lat is None or lon is None or d is None:
            return None
        key = d.strftime("%Y-%m-%d")
        for day in _nk_raw(round(float(lat), 3), round(float(lon), 3)):
            if str(day.get("start_datetime", ""))[:10] == key:
                return max(0, min(4, int(day.get("overall_review") or 0)))
    except Exception:
        return None
    return None

def _star_value(own, nk):
    """own: 0–4 (mô hình); nk: 0–4 hoặc None. Có cả hai → chia đôi (kết quả bội của 0.5)."""
    return own if nk is None else (own + nk) / 2

def _display_star_value(verdict, lat, lon, d):
    """Số sao HIỂN THỊ của một đêm (cùng công thức với bảng AI picks): sao mô hình (trung bình theo giờ)
    trộn với Nippon Kishou theo chế độ star_mode (model | nk | both). Dùng để XẾP HẠNG khớp với số sao người dùng thấy."""
    own = verdict.get("star_avg")
    if own is None:
        _ss = str(verdict.get("stars") or "")
        own = _ss.count("⭐") + _ss.count("★")
    mode = st.session_state.get("star_mode", "both")
    nk = _nk_night_value(lat, lon, d) if mode != "model" else None
    if nk is None:
        return own
    return nk if mode == "nk" else (own + nk) / 2

def _half_star_html(v):
    """4 ngôi sao; v bội của 0.5. Đầy = vàng; nửa sao = nửa TRÁI vàng, nửa PHẢI không màu (chỉ viền); rỗng = chỉ viền.
    Hai lớp dùng cùng glyph ★ (viền bằng text-stroke) nên clip 50% khớp đúng giữa ngôi sao."""
    S = "&#9733;"
    gold  = "color:#facc15;-webkit-text-stroke:1.2px #facc15;text-shadow:0 0 8px rgba(250,204,21,.55);"
    empty = "color:transparent;-webkit-text-stroke:1.2px #cbd5e1;"
    box   = "display:inline-block;margin-right:2px;"
    parts = []
    for k in range(4):
        if v >= k + 1:
            parts.append(f'<span style="{box}{gold}">{S}</span>')
        elif v >= k + 0.5:
            parts.append(f'<span style="{box}position:relative;{empty}">{S}'
                         f'<span style="position:absolute;left:0;top:0;clip-path:inset(0 50% 0 0);{gold}">{S}</span></span>')
        else:
            parts.append(f'<span style="{box}{empty}">{S}</span>')
    return "".join(parts)
# ── END NK STAR FUNCS ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=600, show_spinner=False)
def _current_temp(lat3: float, lon3: float):
    """Nhiệt độ 2 m hiện tại tại toạ độ (lỗi → raise, cache_data không lưu lỗi)."""
    _err = None
    for _try in range(2):                                   # thử lại 1 lần (Open-Meteo đôi khi chậm / 429 thoáng qua)
        try:
            r = requests.get("https://api.open-meteo.com/v1/forecast",
                             params={"latitude": lat3, "longitude": lon3,
                                     "current": "temperature_2m,apparent_temperature,weather_code,is_day", "timezone": "auto"},
                             timeout=8)
            r.raise_for_status()
            c = r.json()["current"]
            break
        except Exception as e:
            _err = e
            if "429" in str(e):          # bị giới hạn tần suất: thử lại ngay chỉ làm tệ hơn
                break
            time.sleep(0.8)
    else:
        raise _err
    return {"t": float(c["temperature_2m"]), "feels": c.get("apparent_temperature"), "time": str(c.get("time", "")),
            "code": c.get("weather_code"), "day": c.get("is_day", 1), "elev": r.json().get("elevation")}

_TEMP_LAST = {}   # (lat3, lon3) -> lần đọc nhiệt độ hiện tại thành công gần nhất (dùng khi API báo 429/lỗi)

@st.cache_data(ttl=3600, show_spinner=False)
def _wx_backfill_past(lat, lon):
    """Open-Meteo mặc định chỉ trả dữ liệu từ 00:00 HÔM NAY. Hàm này lấy thêm 2 ngày đã qua
    để bảng vẫn đủ 18:00→06:00 khi đêm đang xem bắt đầu từ hôm qua."""
    url = (f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
           f"&hourly={_FIELDS}&models=jma_msm,ecmwf_ifs025&wind_speed_unit=ms&timezone=auto"
           f"&past_days=2&forecast_days=1")
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (AstroMapPro/7.0)"}, timeout=12)
        if r.status_code == 200:
            return r.json().get("hourly", {}) or {}
    except Exception:
        pass
    return {}

def _merge_past_hours(hourly, lat, lon):
    """Ghép giờ quá khứ vào TRƯỚC dữ liệu forecast nếu đêm đang xem bắt đầu sớm hơn giờ đầu tiên của API."""
    try:
        if not hourly or not hourly.get("time") or _ep_label != "full":
            return hourly
        first = hourly["time"][0]
        if target_date.strftime("%Y-%m-%dT18:00") >= first:
            return hourly
        past = _wx_backfill_past(lat, lon)
        pt = past.get("time") or []
        n = sum(1 for t in pt if t < first)
        if n == 0:
            return hourly
        merged = {}
        for k, v in hourly.items():
            pv = past.get(k)
            if isinstance(v, list):
                merged[k] = (list(pv[:n]) if isinstance(pv, list) and len(pv) >= n else [None] * n) + list(v)
            else:
                merged[k] = v
        return merged
    except Exception:
        return hourly

# ── PREFETCH TẤT CẢ 7 ĐÊM ngay sau khi có hourly_data ────────────────────────
# Mục đích: warm up cache cho toàn bộ 7 ngày ngay khi chọn location.
# Khi user bấm Next/Prev → _build_night_data đã có cache → gần như instant.
# Chạy tuần tự (không thread) vì @st.cache_data không thread-safe khi write.
def _make_slots_for_offset(base_jst, day_off):
    td = (base_jst + timedelta(days=day_off)).replace(tzinfo=None)
    nd = td + timedelta(days=1)
    return tuple([
        (td.year, td.month, td.day, 18, "18:00", td.strftime("%Y-%m-%d")),
        (td.year, td.month, td.day, 19, "19:00", td.strftime("%Y-%m-%d")),
        (td.year, td.month, td.day, 20, "20:00", td.strftime("%Y-%m-%d")),
        (td.year, td.month, td.day, 21, "21:00", td.strftime("%Y-%m-%d")),
        (td.year, td.month, td.day, 22, "22:00", td.strftime("%Y-%m-%d")),
        (td.year, td.month, td.day, 23, "23:00", td.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  0, "00:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  1, "01:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  2, "02:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  3, "03:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  4, "04:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  5, "05:00", nd.strftime("%Y-%m-%d")),
        (nd.year, nd.month, nd.day,  6, "06:00", nd.strftime("%Y-%m-%d")),
    ])

# ── NIGHT VERDICT (full night 18:00~06:00) ───────────────────────────────────
def _build_night_verdict(table_data, sun_alts=None, moon_illum=None):
    """Tính đánh giá tổng hợp cho cả đêm 18:00~06:00, dựa chủ yếu trên Cloud %
    (và precip/temp để phân biệt mưa/tuyết) — giống Clear Outside / Astrospheric
    nhưng đơn giản, dễ hiểu: PERFECT NIGHT / GOOD STARRY NIGHT / FAIR SKIES /
    PATCHY CLEAR / PARTLY CLOUDY / CLOUDY NIGHT / RAINY NIGHT / SNOWY NIGHT / TOO BRIGHT.

    'Giờ tốt' = slot trời đã tối thiên văn (sun_alt ≤ -12°) và cloud ≤ 25%.

    Trả về dict với tier, icon, stars, sub, màu sắc, v.v."""
    if not table_data:
        return None
    # 13 slots = 18:00..23:00 + 00:00..06:00, nhưng "đêm" chỉ tính 12 giờ (18:00→06:00).
    # Slot 06:00 cuối chỉ là điểm mốc kết thúc (đã là sáng), không tính vào giờ clear.
    if len(table_data) > 12:
        table_data = table_data[:-1]
        if sun_alts is not None:
            sun_alts = sun_alts[:-1]
    if sun_alts is None:
        sun_alts = [-90] * len(table_data)

    total = 0
    rain_hours = 0
    snow_hours = 0
    cloud_vals = []
    star_vals = []        # sao theo giờ (0–4) của các slot tối thiên văn → trung bình cả đêm, khớp với bảng giờ
    # streak[i] = True nếu slot i là "giờ tốt" (trong khung tối thiên văn)
    good_flags = []
    for r, sa in zip(table_data, sun_alts):
        # Chỉ tính các slot trời đã tối thiên văn thực sự (sun_alt ≤ -12°)
        if sa is not None and sa > -12:
            continue
        total += 1
        cloud_str = r.get("☁️", "100%")
        precip    = r.get("_precip", 0.0) or 0.0
        temp_val  = r.get("_temp")
        cloud_pct = int(cloud_str.replace("%","")) if cloud_str.replace("%","").isdigit() else 100
        cloud_vals.append(cloud_pct)
        _sn = r.get("_stars")
        if isinstance(_sn, (int, float)):
            star_vals.append(_sn)

        if precip >= 0.3:
            if temp_val is not None and temp_val < 2.0:
                snow_hours += 1
            else:
                rain_hours += 1

        is_good = (precip < 0.3) and (cloud_pct <= 25)
        good_flags.append(is_good)

    # ── Không có khung giờ tối thiên văn (đêm hè, trời sáng suốt) ──────────────
    if total == 0:
        return {"tier": "TOO BRIGHT", "icon": "🌃", "stars": "✕",
                "sub": "no astro-dark",
                "color": "#94a3b8", "border": "rgba(148,163,184,0.55)",
                "bg": "rgba(10,14,22,0.88)", "anim": "blink-warn",
                "good_hours": 0, "total": 0, "star_avg": 0}

    # ── Tìm cửa sổ liên tiếp dài nhất có điều kiện tốt (longest good streak) ──
    best_streak = 0
    cur_streak = 0
    for g in good_flags:
        if g:
            cur_streak += 1
            best_streak = max(best_streak, cur_streak)
        else:
            cur_streak = 0
    good_hours = sum(good_flags)  # tổng giờ tốt (rời rạc), dùng cho sub-label
    avg_cloud = round(sum(cloud_vals) / len(cloud_vals)) if cloud_vals else 100

    # ── Trăng sáng? (ảnh hưởng đến chụp Milky Way / DSO mờ) ────────────────────
    bright_moon = (moon_illum is not None) and (moon_illum >= 50)

    # ── Smart Labeling: ưu tiên Cloud % trung bình của cả đêm, dễ hiểu ─────────
    if snow_hours >= int(total * 0.3):
        tier = "SNOWY NIGHT"
        icon = "❄️"; stars = "✕"
        color = "#bae6fd"; border = "rgba(186,230,253,0.70)"
        bg    = "rgba(8,18,30,0.88)"; anim = "blink-warn"
        sub   = f"{snow_hours}h snow"
    elif rain_hours >= int(total * 0.3):
        tier = "RAINY NIGHT"
        icon = "🌧️"; stars = "✕"
        color = "#fca5a5"; border = "rgba(239,68,68,0.70)"
        bg    = "rgba(30,8,8,0.88)"; anim = "blink-warn"
        sub   = f"{rain_hours}h rain"
    elif best_streak >= 5 and not bright_moon:
        tier = "PERFECT NIGHT"
        icon = "🌌"; stars = "★★★★"
        color = "#6ee7b7"; border = "rgba(52,211,153,0.75)"
        bg    = "rgba(5,25,18,0.88)"; anim = "blink-smile"
        sub   = f"avg cloud {avg_cloud}%, {best_streak}h clear"
    elif best_streak >= 3 and bright_moon:
        tier = "GOOD STARRY NIGHT"
        icon = "🔭"; stars = "★★★"
        color = "#93c5fd"; border = "rgba(96,165,250,0.70)"
        bg    = "rgba(6,16,30,0.88)"; anim = "blink-smile"
        sub   = f"avg cloud {avg_cloud}%, bright moon"
    elif best_streak >= 1:
        tier = "FAIR SKIES"
        icon = "🌤️"; stars = "★★"
        color = "#fde68a"; border = "rgba(251,191,36,0.65)"
        bg    = "rgba(20,16,4,0.88)"; anim = "blink-neutral"
        sub   = f"avg cloud {avg_cloud}%, {best_streak}h window"
    elif avg_cloud <= 40:
        tier = "PATCHY CLEAR"
        icon = "🌥️"; stars = "★"
        color = "#fef08a"; border = "rgba(250,204,21,0.55)"
        bg    = "rgba(20,16,4,0.88)"; anim = "blink-neutral"
        sub   = f"avg cloud {avg_cloud}%, no long window"
    elif avg_cloud <= 70:
        tier = "PARTLY CLOUDY"
        icon = "🌥️"; stars = "★"
        color = "#fdba74"; border = "rgba(251,146,60,0.55)"
        bg    = "rgba(20,12,4,0.88)"; anim = "blink-neutral"
        sub   = f"avg cloud {avg_cloud}%"
    else:
        tier = "CLOUDY NIGHT"
        icon = "☁️"; stars = "✕"
        color = "#94a3b8"; border = "rgba(148,163,184,0.55)"
        bg    = "rgba(10,14,22,0.88)"; anim = "blink-warn"
        sub   = f"avg cloud {avg_cloud}%"

    if stars == "✕" or not star_vals:
        _star_avg = 0 if stars == "✕" else None
    else:
        _star_avg = round(sum(star_vals) / len(star_vals) * 2) / 2     # làm tròn 0.5
    return {"tier": tier, "icon": icon, "stars": stars, "sub": sub,
            "color": color, "border": border, "bg": bg, "anim": anim,
            "good_hours": good_hours, "best_streak": best_streak, "total": total,
            "star_avg": _star_avg}

# ── Tier → short natural-language weather label (cho fallback "no result") ──
# Dùng tier THỰC TẾ phổ biến nhất trong các verdict đã quét (không phải icon cố định).
_TIER_SHORT_LABEL = {
    "SNOWY NIGHT":      "snow",
    "RAINY NIGHT":      "rain",
    "CLOUDY NIGHT":     "cloud",
    "PARTLY CLOUDY":    "cloud & some clear",
    "PATCHY CLEAR":     "patchy cloud",
    "FAIR SKIES":       "mostly clear",
    "TOO BRIGHT":       "bright sky (no astro-dark)",
}

def _summarize_fallback_tiers(tier_counter):
    """Nhận Counter({tier_name: count}) từ các verdict đã quét (không đạt PERFECT/GOOD),
    trả về label ngắn dựa trên tier PHỔ BIẾN NHẤT thực tế, ví dụ 'cloud & rain'.
    Nếu 2 tier đứng đầu có số lượng gần bằng nhau (>=40% mỗi loại), nối bằng '&'."""
    if not tier_counter:
        return "unsettled weather"
    ranked = tier_counter.most_common(3)
    total_n = sum(tier_counter.values())
    parts = []
    for tier_name, cnt in ranked:
        if cnt / total_n >= 0.30 and tier_name in _TIER_SHORT_LABEL:
            parts.append(_TIER_SHORT_LABEL[tier_name])
        if len(parts) == 2:
            break
    if not parts:
        top_tier = ranked[0][0]
        parts = [_TIER_SHORT_LABEL.get(top_tier, "unsettled weather")]
    # Khử trùng lặp giữ thứ tự
    seen = set(); uniq = []
    for p in parts:
        if p not in seen:
            seen.add(p); uniq.append(p)
    return " & ".join(uniq)

# ── GREAT NIGHT SCAN — quét 27 địa điểm yêu thích × 7 ngày tới ───────────────
# Điều kiện thông báo (AND):
#   1) Moon illumination < 32%
#   2) Có ít nhất 1/27 địa điểm đầu (sao xanh) đạt tier == "PERFECT NIGHT"
#   3) Chỉ báo NGÀY SỚM NHẤT thoả mãn (1-7 ngày tới)
_FAV_30  = [(n,c) for n,c in LOCATION_DATABASE.items()
            if (lambda nm: nm.split(".")[0].strip().isdigit()
                and int(nm.split(".")[0].strip()) <= 30)(n)]
_FAV_50  = [(n,c) for n,c in LOCATION_DATABASE.items()
            if (lambda nm: nm.split(".")[0].strip().isdigit()
                and int(nm.split(".")[0].strip()) <= 50)(n)]
_FAV_ALL = list(LOCATION_DATABASE.items())

# ── REGION REGISTRY — Nhật Bản chia theo 8 vùng địa lý truyền thống + "japan" (toàn quốc) ──
# Mỗi vùng áp dụng đồng nhất cho cả 3 loại lệnh: <region> (scan) / best <region> / tonight <region>
_REGIONS = {
    "hokkaido": {"Hokkaido"},
    "tohoku":   {"Aomori", "Iwate", "Miyagi", "Akita", "Yamagata", "Fukushima"},
    "kanto":    {"Tokyo", "Kanagawa", "Chiba", "Saitama", "Ibaraki", "Tochigi", "Gunma"},
    "chubu":    {"Niigata", "Toyama", "Ishikawa", "Fukui", "Yamanashi", "Nagano", "Gifu", "Shizuoka", "Aichi"},
    "kansai":   {"Osaka", "Kyoto", "Hyogo", "Nara", "Shiga", "Wakayama", "Mie"},
    "chugoku":  {"Tottori", "Shimane", "Okayama", "Hiroshima", "Yamaguchi"},
    "shikoku":  {"Tokushima", "Kagawa", "Ehime", "Kochi"},
    "kyushu":   {"Fukuoka", "Saga", "Nagasaki", "Kumamoto", "Oita", "Miyazaki", "Kagoshima"},
    "okinawa":  {"Okinawa"},
}
_REGION_ORDER = ["hokkaido", "tohoku", "kanto", "chubu", "kansai", "chugoku", "shikoku", "kyushu", "okinawa"]
_REGION_LABELS = {
    "hokkaido": "Hokkaido", "tohoku": "Tohoku", "kanto": "Kanto", "chubu": "Chubu",
    "kansai": "Kansai", "chugoku": "Chugoku", "shikoku": "Shikoku", "kyushu": "Kyushu",
    "okinawa": "Okinawa", "japan": "All Japan",
}
# ── Region representative city center (lat, lon, zoom) — dùng để fly map khi scan ──
_REGION_MAP_CENTER = {
    "hokkaido": (43.0618, 141.3545, 7),   # Sapporo
    "tohoku":   (38.2688, 140.8721, 7),   # Sendai
    "kanto":    (35.6895, 139.6917, 8),   # Tokyo
    "chubu":    (35.1815, 136.9066, 7),   # Nagoya
    "kansai":   (34.6937, 135.5023, 8),   # Osaka
    "chugoku":  (34.3853, 132.4553, 7),   # Hiroshima
    "shikoku":  (33.5597, 133.5311, 7),   # Kochi
    "kyushu":   (33.5904, 130.4017, 7),   # Fukuoka
    "okinawa":  (26.2124, 127.6809, 8),   # Naha
    "japan":    (36.5000, 138.0000, 6),   # Japan center
}
# ── Region representative city display name ────────────────────────────────────
_REGION_CITY_NAME = {
    "hokkaido": "Sapporo, Hokkaido",
    "tohoku":   "Sendai, Miyagi",
    "kanto":    "Tokyo",
    "chubu":    "Nagoya, Aichi",
    "kansai":   "Osaka, Osaka",
    "chugoku":  "Hiroshima, Hiroshima",
    "shikoku":  "Kochi, Kochi",
    "kyushu":   "Fukuoka, Fukuoka",
    "okinawa":  "Naha, Okinawa",
    "japan":    "Japan",
}

# Các đảo xa thuộc Tokyo (quần đảo Izu + Ogasawara) — KHÔNG có đường bộ/ô tô từ
# trung tâm Tokyo, phải đi tàu/máy bay riêng. Loại các đảo này khỏi danh sách quét
# mặc định của vùng "kanto" (AI sẽ chỉ đề xuất địa điểm đất liền đi ô tô được).
# User vẫn có thể hỏi trực tiếp tên đảo (vd "Hachijojima tối nay thế nào") — các
# tool tra cứu theo tên (tool_check_location_darkness/tonight) tìm trên toàn bộ
# LOCATION_DATABASE, không bị ảnh hưởng bởi danh sách loại trừ này.
_KANTO_REMOTE_ISLANDS = {
    "38. Kozushima Maehama 前浜海岸, Tokyo",
    "39. Mikurajima Observatory 御蔵島展望地, Tokyo",
    "40. Hachijojima Nambara 南原千畳岩海岸, Tokyo",
    "83. Aogashima Observatory 青ヶ島展望公園, Tokyo",
    "84. Niijima Habushiura 羽伏浦海岸, Tokyo",
    "85. Shikinejima Tomari Beach 泊海岸, Tokyo",
    "86. Ogasawara Weather Station 小笠原, Tokyo",
    "267. Oshima Mihara-yama 三原山頂上, Tokyo",
    "268. Oshima Habu Port 波浮港, Tokyo",
}

_FAV_RAW_BY_REGION = {
    rk: [(n, c) for n, c in LOCATION_DATABASE.items()
         if n.rsplit(",", 1)[-1].strip() in prefs
         and not (rk == "kanto" and n in _KANTO_REMOTE_ISLANDS)]
    for rk, prefs in _REGIONS.items()
}

def _haversine_km(lat1, lon1, lat2, lon2):
    """Khoảng cách Haversine giữa 2 điểm (km)."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

# Bỏ địa điểm gần nhau <km để tăng tốc scan/best/tonight
def _dedupe_locs_km(locs, km=30):
    kept = []
    for name, coords in locs:
        too_close = any(
            _haversine_km(coords[0], coords[1], kc[0], kc[1]) < km
            for _, kc in kept
        )
        if not too_close:
            kept.append((name, coords))
    return kept

# Mỗi vùng: bản dedupe <60km dùng cho best/tonight, <30km dùng cho scan thường (region-only).
# "japan" = toàn bộ 269 địa điểm (_FAV_ALL), dedupe tương tự các vùng khác.
_FAV_BY_REGION_60 = {rk: _dedupe_locs_km(locs, km=60) for rk, locs in _FAV_RAW_BY_REGION.items()}
_FAV_BY_REGION_30 = {rk: _dedupe_locs_km(locs, km=30) for rk, locs in _FAV_RAW_BY_REGION.items()}
_FAV_BY_REGION_60["japan"] = _dedupe_locs_km(_FAV_ALL, km=60)
_FAV_BY_REGION_30["japan"] = _dedupe_locs_km(_FAV_ALL, km=30)

def _locs_for_region(region_key, for_best_or_tonight):
    """Trả về danh sách địa điểm cho 1 vùng. region_key in _REGION_ORDER + 'japan'.
    for_best_or_tonight=True → dedupe 60km, False (scan thường) → dedupe 30km."""
    table = _FAV_BY_REGION_60 if for_best_or_tonight else _FAV_BY_REGION_30
    return table.get(region_key, table["kanto"])

def _run_great_night_scan(start_day=0, region="kanto"):
    """Quét từ start_day (0-6) trong 7 ngày tới, cho 1 vùng địa lý (region key, hoặc 'japan' = toàn quốc).
    - all_locs: danh sách TẤT CẢ địa điểm PERFECT NIGHT trong ngày sớm nhất thoả (sau khi lọc <20km)
    - loc_name / loc_coords: địa điểm đầu tiên (để hiển thị banner chính)
    Trả về None nếu không có ngày nào thoả (kèm "_fallback_tiers": Counter tier thực tế đã quét,
    để hiển thị fallback "cloud & rain in (region) next 7 days" dựa trên dữ liệu thật)."""
    _fallback_tiers = Counter()
    for day_off in range(start_day, 7):
        d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
        moon_illum, _ = get_moon_phase_percent(d)
        if moon_illum >= 32:
            continue
        slots = _make_slots_for_offset(_night_base_jst, day_off)
        _locs_to_scan = _locs_for_region(region, for_best_or_tonight=False)
        perfect_locs = []  # (loc_name, loc_coords, verdict) tất cả địa điểm pass
        for loc_name, loc_coords in _locs_to_scan:
            lat, lon = loc_coords
            try:
                hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
            except Exception:
                continue
            if not hourly:
                continue
            frozen = tuple(
                (k, tuple(v) if isinstance(v, list) else v)
                for k, v in hourly.items()
            )
            try:
                table, _, _, sun_alts, *_r = _build_night_data(
                    lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0
                )
            except Exception:
                continue
            verdict = _build_night_verdict(table, sun_alts, moon_illum)
            if verdict:
                _fallback_tiers[verdict["tier"]] += 1
            if verdict and verdict["tier"] == "PERFECT NIGHT":
                perfect_locs.append((loc_name, loc_coords, verdict))

        if not perfect_locs:
            continue

        # ── Lọc bỏ các địa điểm gần nhau < 20km (giữ lại địa điểm đầu tiên) ──
        deduped = []
        for entry in perfect_locs:
            _, coords, _ = entry
            too_close = False
            for kept in deduped:
                _, kept_coords, _ = kept
                if _haversine_km(coords[0], coords[1], kept_coords[0], kept_coords[1]) < 20:
                    too_close = True
                    break
            if not too_close:
                deduped.append(entry)

        first_name, first_coords, first_verdict = deduped[0]
        return {
            "date": d, "day_off": day_off,
            "loc_name": first_name, "loc_coords": first_coords,
            "moon_illum": moon_illum, "verdict": first_verdict,
            "all_locs": deduped,  # [(loc_name, loc_coords, verdict), ...]
            "region": region,
        }
    return {"_fallback": True, "_fallback_label": _summarize_fallback_tiers(_fallback_tiers)} if _fallback_tiers else None

# ── BEST NIGHT SCAN — quét toàn bộ 7 ngày × N địa điểm, chọn top 3 tốt nhất ────────
# Tiêu chí: moon<35%, tier=PERFECT NIGHT(4★) > GOOD STARRY NIGHT(3★), streak dài nhất.
# Ưu tiên cuối tuần (Fri=4, Sat=5, Sun=6). Weekday (Mon-Thu) hiển thị màu trắng.
_WEEKEND_DAYS = {4, 5, 6}  # weekday(): Mon=0..Sun=6; Fri=4, Sat=5, Sun=6

def _run_best_scan(region="kanto", limit=3):
    """Quét 7 ngày tới cho 1 vùng địa lý (region key, hoặc 'japan' = toàn quốc), trả về top 3 (dedupe <60km).
    - Ưu tiên cuối tuần (Fri/Sat/Sun) trước Mon-Thu.
    - Trong cùng tier + streak: ưu tiên cuối tuần, rồi streak dài hơn.
    - Trả về None nếu không có kết quả nào."""
    _TIER_RANK = {"PERFECT NIGHT": 2, "GOOD STARRY NIGHT": 1}
    _locs = _locs_for_region(region, for_best_or_tonight=True)
    try:   # tải SONG SONG thời tiết cả vùng (trước đây tải lần lượt từng điểm → chậm); sau đó fetch_weather_7days lấy từ kho/cache
        _wx_prefetch([tuple(_c) for _n, _c in _locs])
    except Exception:
        pass
    # candidates: list of (tier_rank, is_weekend, streak, good_hours, date, day_off, loc_name, loc_coords, verdict, moon_illum)
    candidates = []
    _fallback_tiers = Counter()
    _moon_seen = []
    for day_off in range(0, 7):
        d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
        moon_illum, _ = get_moon_phase_percent(d)
        _moon_seen.append(moon_illum)
        if moon_illum >= 41.5:
            continue
        is_weekend = d.weekday() in _WEEKEND_DAYS
        slots = _make_slots_for_offset(_night_base_jst, day_off)
        for loc_name, loc_coords in _locs:
            lat, lon = loc_coords
            try:
                hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
            except Exception:
                continue
            if not hourly:
                continue
            frozen = tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in hourly.items())
            try:
                table, _, _, sun_alts, *_ = _build_night_data(
                    lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0)
            except Exception:
                continue
            verdict = _build_night_verdict(table, sun_alts, moon_illum)
            if not verdict:
                continue
            _fallback_tiers[verdict["tier"]] += 1
            rank = _TIER_RANK.get(verdict["tier"], 0)
            if rank == 0:
                continue
            streak = verdict.get("best_streak", 0)
            good_hours = verdict.get("good_hours", 0)
            candidates.append((rank, int(is_weekend), streak, good_hours, d, day_off, loc_name, loc_coords, verdict, moon_illum))

    if not candidates and not _fallback_tiers and _moon_seen and min(_moon_seen) >= 41.5:
        # Mọi đêm trong 7 ngày đều trăng sáng ≥41.5% nên bị loại — KHÔNG phải lỗi dữ liệu thời tiết
        return {"_fallback": True,
                "_fallback_label": "moon too bright every night this week (moon illumination %.0f%%-%.0f%%, "
                                   "threshold 41.5%%) - weather data loaded fine" % (min(_moon_seen), max(_moon_seen))}
    if not candidates:
        return {"_fallback": True, "_fallback_label": _summarize_fallback_tiers(_fallback_tiers)} if _fallback_tiers else None

    # Sort: tier_rank DESC, is_weekend DESC, streak DESC, good_hours DESC
    candidates.sort(key=lambda x: (x[0], x[1], x[2], x[3]), reverse=True)

    # Pick top 3, dedupe by location <60km
    # Guarantee: at least 1 weekend (Fri/Sat/Sun) slot in top3 if any exists.
    # Strategy: first fill normally from sorted list, then if no weekend found,
    # swap the worst non-weekend slot for the best available weekend candidate.
    _short = []
    seen_coords = []
    for cand in candidates:
        _rk, _we, _stk, _gh, d, day_off, loc_name, loc_coords, verdict, moon_illum = cand
        # Dedupe location: skip nếu trong vòng 60km với địa điểm đã chọn
        too_close = any(
            _haversine_km(loc_coords[0], loc_coords[1], sc[0], sc[1]) < 60
            for sc in seen_coords
        )
        if too_close:
            continue
        seen_coords.append(loc_coords)
        _sv = _display_star_value(verdict, loc_coords[0], loc_coords[1], d)
        _short.append((_sv, _rk, _we, _stk, _gh, (d, day_off, loc_name, loc_coords, verdict, moon_illum)))
        if len(_short) >= 12:
            break
    # Xếp theo số sao hiển thị (mô hình + Nippon Kishou) → tier → cuối tuần → streak → giờ tốt
    _short.sort(key=lambda x: x[:5], reverse=True)
    top3 = [x[5] for x in _short[:limit]]

    # Guarantee at least 1 weekend in top3
    if top3:
        _has_weekend_in_top3 = any(d.weekday() in _WEEKEND_DAYS for d, *_ in top3)
        if not _has_weekend_in_top3:
            # Find best weekend candidate NOT already in top3 (dedupe <60km vs existing)
            _seen_top3_coords = [lc for _, _, _, lc, _, _ in top3]
            for cand in candidates:
                _, _is_we, _, _, d_we, do_we, ln_we, lc_we, vd_we, mi_we = cand
                if not _is_we:
                    continue
                too_close = any(
                    _haversine_km(lc_we[0], lc_we[1], sc[0], sc[1]) < 60
                    for sc in _seen_top3_coords
                )
                if too_close:
                    continue
                # Swap out the last (worst) slot in top3 for this weekend entry
                top3[-1] = (d_we, do_we, ln_we, lc_we, vd_we, mi_we)
                break

    if not top3:
        return {"_fallback": True, "_fallback_label": _summarize_fallback_tiers(_fallback_tiers)} if _fallback_tiers else None

    # Xác định is_weekend cho từng kết quả
    top3_with_weekend = []
    for (d, day_off, loc_name, loc_coords, verdict, moon_illum) in top3:
        is_weekend = d.weekday() in _WEEKEND_DAYS
        top3_with_weekend.append((d, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend))

    # Primary result = top3[0]
    d0, day_off0, loc_name0, loc_coords0, verdict0, moon_illum0, _ = top3_with_weekend[0]
    return {
        "date": d0, "day_off": day_off0,
        "loc_name": loc_name0, "loc_coords": loc_coords0,
        "moon_illum": moon_illum0, "verdict": verdict0,
        "all_locs": [(loc_name0, loc_coords0, verdict0)],  # vòng tròn map chỉ cho loc chính
        "top3": top3_with_weekend,  # [(date, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend)]
        "region": region,
    }

# ── TONIGHT SCAN — quét đêm nay (day_off=0) cho Kanto hoặc toàn quốc ────────
def _run_tonight_scan(region="kanto", limit=3):
    """Quét đêm nay (day_off=0) và trả về top3 địa điểm tốt nhất màu pink, cho 1 vùng địa lý.
    region='japan' → 269 địa điểm toàn quốc, khác → vùng tương ứng (dedupe <60km).
    - Không yêu cầu moon < 35% (tonight hiển thị kết quả dù trăng sáng).
    - Tiêu chí: tier PERFECT NIGHT > GOOD STARRY NIGHT, streak dài nhất.
    Trả về None nếu không có kết quả nào."""
    _TIER_RANK = {"PERFECT NIGHT": 2, "GOOD STARRY NIGHT": 1}
    _locs = _locs_for_region(region, for_best_or_tonight=True)
    try:   # tải SONG SONG thời tiết cả vùng (trước đây tải lần lượt từng điểm → chậm); sau đó fetch_weather_7days lấy từ kho/cache
        _wx_prefetch([tuple(_c) for _n, _c in _locs])
    except Exception:
        pass
    day_off = 0
    d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
    moon_illum, _ = get_moon_phase_percent(d)
    slots = _make_slots_for_offset(_night_base_jst, day_off)
    candidates = []
    _fallback_tiers = Counter()
    for loc_name, loc_coords in _locs:
        lat, lon = loc_coords
        try:
            hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
        except Exception:
            continue
        if not hourly:
            continue
        frozen = tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in hourly.items())
        try:
            table, _, _, sun_alts, *_ = _build_night_data(
                lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0)
        except Exception:
            continue
        verdict = _build_night_verdict(table, sun_alts, moon_illum)
        if not verdict:
            continue
        _fallback_tiers[verdict["tier"]] += 1
        rank = _TIER_RANK.get(verdict["tier"], 0)
        if rank == 0:
            continue
        streak = verdict.get("best_streak", 0)
        good_hours = verdict.get("good_hours", 0)
        candidates.append((rank, streak, good_hours, loc_name, loc_coords, verdict, moon_illum))

    if not candidates:
        return {"_fallback": True, "_fallback_label": _summarize_fallback_tiers(_fallback_tiers)} if _fallback_tiers else None

    candidates.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)

    # Shortlist 12 địa điểm (dedupe <60km) theo tier/streak, rồi XẾP LẠI theo số sao hiển thị
    # (sao mô hình + Nippon Kishou) để thứ hạng #1/#2/#3 khớp với số sao người dùng nhìn thấy.
    _short = []
    seen_coords = []
    for cand in candidates:
        rank, streak, good_hours, loc_name, loc_coords, verdict, moon_illum = cand
        too_close = any(
            _haversine_km(loc_coords[0], loc_coords[1], sc[0], sc[1]) < 60
            for sc in seen_coords
        )
        if too_close:
            continue
        seen_coords.append(loc_coords)
        _sv = _display_star_value(verdict, loc_coords[0], loc_coords[1], d)
        _short.append((_sv, rank, streak, good_hours, (d, day_off, loc_name, loc_coords, verdict, moon_illum, False)))
        if len(_short) >= 12:
            break
    _short.sort(key=lambda x: x[:4], reverse=True)
    top3 = [x[4] for x in _short[:limit]]

    if not top3:
        return {"_fallback": True, "_fallback_label": _summarize_fallback_tiers(_fallback_tiers)} if _fallback_tiers else None

    d0, day_off0, loc_name0, loc_coords0, verdict0, moon_illum0, _ = top3[0]
    return {
        "date": d0, "day_off": day_off0,
        "loc_name": loc_name0, "loc_coords": loc_coords0,
        "moon_illum": moon_illum0, "verdict": verdict0,
        "all_locs": [(loc_name0, loc_coords0, verdict0)],
        "top3": top3,
        "_is_tonight": True,
        "region": region,
    }
# ------------------------------------------------------------------------------
# KHỐI B — AI TOOLS: bọc lại các hàm scan/bortle đã có sẵn thành "tool" cho
# Gemini. Nguyên tắc: KHÔNG viết lại logic thời tiết/bortle/moon — chỉ convert
# output (datetime, tuple, dict UI-only) thành dict JSON gọn, dễ đọc cho AI.
# DÁN THAY THẾ TOÀN BỘ KHỐI B CŨ (sau khi _run_tonight_scan kết thúc, trước
# "# ── MKW SCAN...").
# ------------------------------------------------------------------------------

def _serialize_scan_result(result):
    """Chuẩn hoá output của _run_best_scan / _run_tonight_scan thành dict JSON-safe,
    bỏ các field chỉ dùng cho UI (color/border/bg/anim)."""
    if result is None:
        return {"found": False, "reason": "No data available — the weather data may have failed to load."}
    if result.get("_fallback"):
        return {
            "found": False,
            "reason": f"No night was good enough within the scanned range. "
                      f"Most common condition: {result.get('_fallback_label', 'unknown')}.",
        }

    def _one(d, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend=None):
        return {
            "date": d.strftime("%Y-%m-%d (%a)") if hasattr(d, "strftime") else str(d),
            "days_from_today": day_off,
            "location_name": loc_name,
            "lat": loc_coords[0],
            "lon": loc_coords[1],
            "sky_tier": verdict.get("tier"),          # PERFECT NIGHT / GOOD STARRY NIGHT / ...
            "stars": verdict.get("stars"),
            "star_avg": verdict.get("star_avg"),
            "detail": verdict.get("sub"),              # vd "avg cloud 12%, 6h clear"
            "clear_hours": verdict.get("good_hours"),
            "moon_illumination_pct": round(moon_illum, 1) if moon_illum is not None else None,
            "is_weekend": bool(is_weekend) if is_weekend is not None else None,
            # điểm Nippon Kishou cho cả đêm (0–4; chỉ có cho 3 đêm đầu)
            "nippon_kishou_star_index": _nk_night_value(loc_coords[0], loc_coords[1], d if hasattr(d, "strftime") else None),
        }

    top3 = result.get("top3", [])
    is_weekend_best = top3[0][6] if top3 and len(top3[0]) > 6 else None
    best = _one(result["date"], result["day_off"], result["loc_name"], result["loc_coords"],
                result["verdict"], result["moon_illum"], is_weekend_best)

    alternatives = []
    for row in top3[1:]:
        d, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend = row
        alternatives.append(_one(d, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend))

    return {"found": True, "best": best, "alternatives": alternatives}

def tool_scan_best_weekend(region: str = "kanto", top_n: int = 3) -> dict:
    """Tìm địa điểm và ngày chụp ảnh sao TỐT NHẤT trong 7 ngày tới, ưu tiên cuối tuần
    (Thứ 6/7/Chủ Nhật). Dùng khi user hỏi mơ hồ về thời gian: 'cuối tuần này',
    'tuần này', 'vài ngày tới', hoặc không nói rõ đêm nào.

    Args:
        region: vùng địa lý Nhật Bản cần quét. Phải là một trong:
            'hokkaido', 'tohoku', 'kanto', 'chubu', 'kansai', 'chugoku',
            'shikoku', 'kyushu', 'okinawa', 'japan' (japan = toàn quốc, chậm hơn).
            Mặc định 'kanto' nếu user không nói rõ vùng nào.
        top_n: số địa điểm cần trả về (1-5, mặc định 3). Khi user yêu cầu N địa điểm
            (vd '5 điểm', '4 chỗ') thì truyền top_n=N.

    Returns:
        dict: {"found": true, "best": {...}, "alternatives": [...]}
        hoặc {"found": false, "reason": "..."} nếu không có đêm nào đủ đẹp.
    """
    return _serialize_scan_result(_run_best_scan(region=region, limit=max(1, min(5, int(top_n or 3)))))

def tool_scan_tonight(region: str = "kanto", top_n: int = 3) -> dict:
    """Kiểm tra điều kiện chụp ảnh sao ĐÊM NAY (chỉ đêm nay, không phải ngày khác)
    cho 1 vùng địa lý. Dùng khi user hỏi cụ thể 'tối nay', 'đêm nay'.

    Args:
        region: vùng địa lý, cùng danh sách như tool_scan_best_weekend. Mặc định 'kanto'.
        top_n: số địa điểm cần trả về (1-5, mặc định 3). Khi user yêu cầu N địa điểm
            (vd '5 điểm', '4 chỗ') thì truyền top_n=N.

    Returns:
        dict cùng cấu trúc như tool_scan_best_weekend, nhưng chỉ xét đêm nay.
    """
    return _serialize_scan_result(_run_tonight_scan(region=region, limit=max(1, min(5, int(top_n or 3)))))

def tool_check_location_darkness(location_name: str) -> dict:
    """Tra cứu độ tối bầu trời (thang Bortle 1.0-9.0 theo bước 0.1, 1 = tối nhất/đẹp nhất) của MỘT
    địa điểm cụ thể đã có trong database, theo tên hoặc từ khoá gần đúng.
    CHỈ dùng khi user hỏi về 1 địa điểm cụ thể đã biết tên VÀ chỉ hỏi về mức
    ô nhiễm ánh sáng — KHÔNG dùng cho câu hỏi liên quan thời tiết đêm nay (dùng
    tool_check_location_tonight cho việc đó), cũng KHÔNG dùng để tìm địa điểm mới.

    Args:
        location_name: tên hoặc từ khoá gần đúng, ví dụ 'Jogashima', 'Kamikochi'.

    Returns:
        dict: {"found": true, "matched_name", "lat", "lon", "bortle_class", "sqm"}
        hoặc {"found": false, "reason": "..."} nếu không khớp địa điểm nào.
    """
    needle = location_name.strip().lower()
    match = next(((n, c) for n, c in LOCATION_DATABASE.items() if needle in n.lower()), None)
    if not match:
        return {"found": False, "reason": f"No location matching '{location_name}' was found in the database."}
    name, (lat, lon) = match
    bortle, sqm = calculate_accurate_bortle(lat, lon)
    return {"found": True, "matched_name": name, "lat": lat, "lon": lon,
            "bortle_class": bortle, "sqm": sqm}

def _infer_region_from_loc_name(loc_name: str) -> str:
    """Suy ra region key (kanto, kansai, ...) từ tên địa điểm, dựa theo tỉnh
    (phần sau dấu phẩy cuối cùng trong tên, vd '..., Kanagawa' -> kanto)."""
    pref = loc_name.rsplit(",", 1)[-1].strip()
    for rk, prefs in _REGIONS.items():
        if pref in prefs:
            return rk
    return "kanto"  # fallback an toàn nếu không khớp tỉnh nào

def _night_verdict_for_single_loc(lat, lon, day_off=0):
    """Tính verdict thời tiết đêm cho 1 toạ độ cụ thể (không quét cả vùng).
    day_off=0 -> tối nay. Trả về None nếu lỗi tải thời tiết."""
    d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
    moon_illum, _ = get_moon_phase_percent(d)
    slots = _make_slots_for_offset(_night_base_jst, day_off)
    try:
        hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
    except Exception:
        return None
    if not hourly:
        return None
    frozen = tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in hourly.items())
    try:
        table, _, _, sun_alts, *_ = _build_night_data(
            lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0)
    except Exception:
        return None
    verdict = _build_night_verdict(table, sun_alts, moon_illum)
    if not verdict:
        return None
    return {"verdict": verdict, "moon_illum": moon_illum}

def tool_check_location_tonight(location_name: str) -> dict:
    """Kiểm tra điều kiện chụp ảnh sao ĐÊM NAY tại MỘT địa điểm cụ thể theo tên
    (không phải quét cả vùng). Dùng khi user hỏi về 1 địa điểm cụ thể cho tối nay,
    ví dụ 'Jogashima tối nay thế nào', 'Kamikochi có sao không'.

    QUAN TRỌNG: nếu kết quả trả về is_good=false (thời tiết/mây không tốt tại
    địa điểm này), hãy GỌI THÊM tool_scan_tonight với region=giá trị "region"
    trong kết quả này, để tìm địa điểm thay thế tốt hơn trong cùng khu vực,
    rồi đề xuất tên các địa điểm đó cho user thay vì chỉ báo "không tốt".

    Args:
        location_name: tên hoặc từ khoá gần đúng của địa điểm, vd 'Jogashima'.

    Returns:
        dict: {"found": true, "matched_name", "lat", "lon", "region",
               "sky_tier", "stars", "detail", "clear_hours",
               "moon_illumination_pct", "is_good": bool}
        hoặc {"found": false, "reason": "..."} nếu không khớp địa điểm/lỗi thời tiết.
    """
    needle = location_name.strip().lower()
    match = next(((n, c) for n, c in LOCATION_DATABASE.items() if needle in n.lower()), None)
    if not match:
        return {"found": False, "reason": f"No location matching '{location_name}' was found in the database."}
    name, (lat, lon) = match
    region = _infer_region_from_loc_name(name)
    result = _night_verdict_for_single_loc(lat, lon, day_off=0)
    if not result:
        return {"found": False, "reason": f"Could not get weather data for {name}."}
    verdict = result["verdict"]
    tier_rank = {"PERFECT NIGHT": 2, "GOOD STARRY NIGHT": 1}.get(verdict["tier"], 0)
    return {
        "found": True,
        "matched_name": name,
        "lat": lat, "lon": lon,
        "region": region,
        "sky_tier": verdict.get("tier"),
        "stars": verdict.get("stars"),
        "star_avg": verdict.get("star_avg"),
        "detail": verdict.get("sub"),
        "clear_hours": verdict.get("good_hours"),
        "moon_illumination_pct": round(result["moon_illum"], 1) if result["moon_illum"] is not None else None,
        "is_good": tier_rank >= 1,
        "nippon_kishou_star_index": _nk_night_value(lat, lon, _night_base_jst),
    }

_EN_WD_AI = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

def _ai_cand_day_off(c):
    """Số ngày (0-6) từ đêm đầu tiên tới đêm của candidate. Tính từ chính ngày hiển thị (c["date"]) cho khớp với bảng AI picks;
    thiếu ngày thì dùng days_from_today."""
    try:
        if c.get("date"):
            _dd = datetime.strptime(str(c["date"])[:10], "%Y-%m-%d").date()
            return max(0, min(6, (_dd - _night_base_jst.date()).days))
    except Exception:
        pass
    try:
        return max(0, min(6, int(c.get("days_from_today") or 0)))
    except (TypeError, ValueError):
        return 0

def _ai_panel_row(c):
    """Một dòng của bảng tóm tắt AI trên bản đồ (từ dict candidate/tool): tên, ngày, sao, mây, trăng, Bortle."""
    short, _, pref = _disp_name(c.get("matched_name") or c.get("location_name") or "").partition(",")
    d = None
    try:
        if c.get("date"):
            d = datetime.strptime(str(c["date"])[:10], "%Y-%m-%d")
        elif c.get("sky_tier") is not None:          # tool tra cứu 1 địa điểm cho đêm nay
            d = _night_base_jst.replace(tzinfo=None)
    except Exception:
        d = None
    bortle = c.get("bortle_class")
    if bortle is None and "lat" in c:
        try:
            bortle = calculate_accurate_bortle(c["lat"], c["lon"])[0]
        except Exception:
            bortle = None
    # sao: (mô hình + Nippon Kishou)/2 cho 3 đêm đầu, theo chế độ đang chọn ở bảng giờ (model | nk | both)
    # sao của mô hình: trung bình sao theo giờ cả đêm (khớp bảng); thiếu thì đếm ký tự sao (★ hoặc ⭐) của verdict
    _own = c.get("star_avg")
    if _own is None and c.get("stars"):
        _ss = str(c.get("stars"))
        _own = _ss.count("⭐") + _ss.count("★")
    _sm = st.session_state.get("star_mode", "both")
    _nk = _nk_night_value(c.get("lat"), c.get("lon"), d) if (d and _sm != "model") else None
    if _own is None:
        _sv = _nk
    elif _nk is None:
        _sv = _own
    else:
        _sv = _nk if _sm == "nk" else (_own + _nk) / 2
    return {"name": short.strip(), "pref": pref.strip(),
            "date": f"{d.month}/{d.day} {_EN_WD_AI[d.weekday()]}" if d else "",
            "stars_val": _sv, "nk": _nk,
            "tier": c.get("sky_tier"), "stars": c.get("stars") or "",
            "detail": c.get("detail") or "", "moon": c.get("moon_illumination_pct"),
            "wk": bool(c.get("is_weekend")), "bortle": bortle,
            "day_off": _ai_cand_day_off(c)}

def _ai_mentioned_cands(answer_text, all_cands, max_n=5):
    """Các địa điểm AI THỰC SỰ nêu tên trong câu trả lời, lấy từ kết quả của MỌI lần gọi tool trong lượt này
    (không chỉ lần gọi cuối), theo thứ tự xuất hiện trong văn bản. Dùng để vẽ vòng tròn/bảng AI picks/ghim map khớp với lời AI."""
    txt = re.sub(r"\s+", " ", str(answer_text or "")).lower()
    txt_sq = re.sub(r"[^a-z0-9]", "", txt)          # bản "dán liền" để khớp tên viết khác dấu cách/gạch nối/dấu nháy
    found = {}
    for c in all_cands:
        if "lat" not in c:
            continue
        short = _disp_name(c.get("matched_name") or c.get("location_name") or "").partition(",")[0].strip()
        latin = re.sub(r"[^A-Za-z0-9 .'’-]", "", short).strip()
        pos = []
        for k in {short.lower(), latin.lower()}:
            if len(k) < 4:
                continue
            m = re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", txt)
            if m:
                pos.append(m.start())
        if not pos:
            for k in {short.lower(), latin.lower()}:
                ksq = re.sub(r"[^a-z0-9]", "", k)
                if len(ksq) >= 6 and ksq in txt_sq:
                    pos.append(txt_sq.find(ksq))
        if not pos:
            continue
        found[(round(c["lat"], 3), round(c["lon"], 3))] = (min(pos), c)   # cùng địa điểm gọi nhiều lần → lấy kết quả mới nhất
    cs = [c for _, c in sorted(found.values(), key=lambda x: x[0])]
    if len(cs) > 1:
        cs = [c for c in cs if c.get("is_good") is not False] or cs        # bỏ địa điểm ban đầu đã được báo là không tốt
    return cs[:max_n]

def ask_astro_ai(user_question: str):
    """Gửi câu hỏi tới Gemini KÈM LỊCH SỬ hội thoại (st.session_state.astro_ai_history)
    để AI nhớ ngữ cảnh câu trước (vd hỏi tiếp 'thế cuối tuần thì sao' sau khi đã hỏi
    về Hokkaido). Lịch sử chỉ lưu text câu hỏi + câu trả lời cuối, không lưu các
    bước gọi tool trung gian (để tránh phình payload không cần thiết).

    Trả về tuple (answer_text: str, fly_to: dict|None).
    """
    st.session_state._ai_rings = []     # mỗi câu hỏi mới → bỏ vòng tròn + bảng tóm tắt của câu trước
    st.session_state._ai_panel = []
    now_jst = datetime.now(timezone(timedelta(hours=9)))
    system_prompt = (
        f"Hôm nay là {now_jst.strftime('%A, %Y-%m-%d')} (giờ Nhật Bản, JST). "
        "Bạn là trợ lý tư vấn địa điểm/thời điểm chụp ảnh thiên văn (sao, Milky Way) "
        "ở Nhật Bản, gắn liền với 1 bản đồ Bortle + dự báo thời tiết đã có sẵn. Đây "
        "là 1 cuộc hội thoại nhiều lượt — nếu câu hỏi hiện tại thiếu chi tiết (vd "
        "'thế cuối tuần thì sao' không nói lại vùng/địa điểm), hãy DÙNG LẠI vùng/địa "
        "điểm đã nhắc ở các lượt hỏi trước trong hội thoại này.\n\n"
        "QUY TẮC CHỌN TOOL:\n"
        "- Nếu user hỏi về 1 địa điểm CỤ THỂ cho tối nay (vd 'Jogashima tối nay thế "
        "nào') -> gọi tool_check_location_tonight trước. Nếu is_good=false, gọi "
        "THÊM tool_scan_tonight(region=<region trả về>) để tìm chỗ tốt hơn, rồi đề "
        "xuất tên các chỗ đó thay vì điểm ban đầu.\n"
        "- Nếu user hỏi mơ hồ về thời gian ('cuối tuần này', 'vài ngày tới') không "
        "gắn với 1 địa điểm cụ thể -> gọi tool_scan_best_weekend.\n"
        "- Nếu user hỏi 'tối nay'/'đêm nay' chung chung không gắn địa điểm cụ thể "
        "-> gọi tool_scan_tonight.\n"
        "- Nếu chỉ hỏi độ tối bầu trời (Bortle) của 1 nơi, không liên quan thời tiết "
        "-> gọi tool_check_location_darkness.\n"
        "- Nếu user yêu cầu N địa điểm (vd '5 điểm', '4 chỗ') -> gọi tool_scan_* với top_n=N (tối đa 5) "
        "và chỉ nêu đúng các địa điểm tool trả về, không tự thêm địa điểm khác.\n"
        "- LUÔN gọi ít nhất 1 tool trước khi trả lời, không được tự bịa thời tiết/"
        "địa điểm/toạ độ.\n"
        "- Vùng 'kanto' đã TỰ ĐỘNG loại bỏ các đảo xa không đi ô tô được (Ogasawara, "
        "Aogashima, Hachijojima, Kozushima, Mikurajima, Niijima, Shikinejima, Oshima) "
        "— bạn không cần tự lọc lại, các địa điểm tool trả về cho 'kanto' đều là đất "
        "liền/đi ô tô được. Nếu user hỏi riêng về 1 đảo xa cụ thể theo tên, cứ gọi "
        "tool_check_location_darkness/tool_check_location_tonight với đúng tên đảo đó.\n\n"
        "Reply briefly (3-5 sentences) in a friendly tone, in the SAME language as the user's LATEST message "
        "(English question → English answer, Vietnamese → Vietnamese, Japanese → Japanese, and so on; if the "
        "latest message is mixed, use the language the user mainly wrote in). Place names stay as they are. "
        "If the original location is poor and you suggest other places, say so clearly (in the user's language), "
        "e.g. 'The weather at Jogashima is not good; better options are Kamikochi, JAXA...', with the reasons "
        "(cloud %, moon %, Bortle). If a result includes 'nippon_kishou_star_index' (0-4: the Nippon Kishou "
        "nightly star rating, only available for the first 3 nights), mention it too.\n\n"
        "QUAN TRỌNG — ĐỒNG BỘ BẢN ĐỒ/LỊCH: khi bạn dùng tool trả về "
        "{\"found\": true, \"best\": {...}, \"alternatives\": [...]} (hoặc 1 địa điểm "
        "đơn từ tool_check_location_*), hãy trình bày địa điểm '1.' trong câu trả lời "
        "CHÍNH LÀ object 'best' (không tự đảo thứ tự theo cảm tính riêng). Danh sách "
        "'2.', '3.' (nếu có) lấy theo đúng thứ tự 'alternatives'. Sau khi trả lời "
        "xong, LUÔN thêm 1 dòng cuối cùng riêng biệt theo đúng định dạng "
        "'[[PICK:N]]' trong đó N là chỉ số của địa điểm bạn vừa nêu là lựa chọn số 1 "
        "(0 = best, 1 = alternatives[0], 2 = alternatives[1]; dùng 0 nếu tool chỉ trả "
        "về 1 địa điểm đơn; dùng -1 nếu không có địa điểm nào để ghim bản đồ, vd chỉ "
        "trả lời chung chung không dựa trên tool). Dòng '[[PICK:N]]' này sẽ bị ẩn "
        "khỏi người dùng, chỉ dùng để hệ thống tự cập nhật bản đồ + lịch, nên đừng "
        "giải thích gì thêm về nó.\n\n"
        "NGOÀI RA, ngay TRƯỚC dòng '[[PICK:N]]', thêm 1 dòng riêng '[[SHOW:i,j,k]]' "
        "liệt kê chỉ số của TẤT CẢ các địa điểm bạn THỰC SỰ nêu tên trong câu trả lời "
        "(0 = best, 1 = alternatives[0], 2 = alternatives[1]; vd '[[SHOW:0,1,2]]' nếu "
        "nêu cả 3, '[[SHOW:0]]' nếu chỉ nêu 1). Hệ thống dùng nó để vẽ vòng tròn nhấp "
        "nháy quanh các địa điểm đó trên bản đồ. Dùng '[[SHOW:]]' nếu không nêu địa điểm "
        "nào. Dòng này cũng bị ẩn khỏi người dùng, đừng giải thích gì về nó."
    )

    history = st.session_state.get("astro_ai_history", [])
    contents = history + [{"role": "user", "parts": [{"text": user_question}]}]

    last_result = {"data": None, "tool": None}
    all_cands = []      # candidate của MỌI lần gọi tool trong lượt này (AI có thể gọi nhiều tool rồi trả lời theo lần gọi trước)

    def _wrap(fn):
        @functools.wraps(fn)
        def wrapped(*args, **kwargs):
            out = fn(*args, **kwargs)
            if isinstance(out, dict) and out.get("found"):
                last_result["data"] = out
                last_result["tool"] = fn.__name__
                all_cands.extend(c for c in ([out] if "lat" in out else [out.get("best")] + list(out.get("alternatives", [])))
                                 if isinstance(c, dict) and "lat" in c)
            return out
        return wrapped

    wrapped_tools = [_wrap(tool_scan_best_weekend),
                      _wrap(tool_scan_tonight),
                      _wrap(tool_check_location_darkness),
                      _wrap(tool_check_location_tonight)]

    answer_text = None
    last_err = None

    _use_thinking = True     # "suy nghĩ" ở mức thấp: chọn tool + viết 3-5 câu không cần suy luận sâu → nhanh hơn rõ rệt
    for model in ASTRO_AI_MODEL_CANDIDATES:
        for attempt in range(2):  # tối đa 1 lần thử lại cho mỗi model nếu dính 429
            try:
                _cfg = dict(system_instruction=system_prompt, tools=wrapped_tools)
                if _use_thinking:
                    try:
                        _cfg["thinking_config"] = genai_types.ThinkingConfig(thinking_level="LOW")
                    except Exception:
                        _use_thinking = False
                response = _astro_ai_client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=genai_types.GenerateContentConfig(**_cfg),
                )
                answer_text = response.text or "(The AI could not answer. Please try another question.)"
                break
            except Exception as e:
                last_err = e
                msg = str(e)
                if _use_thinking and "thinking" in msg.lower():
                    _use_thinking = False      # model/SDK không hỗ trợ cấu hình này → thử lại không có nó
                    continue
                is_quota_err = "429" in msg or "RESOURCE_EXHAUSTED" in msg
                if is_quota_err and attempt == 0:
                    # Đọc đúng số giây Google yêu cầu chờ (vd "retry in 32.1s")
                    m = re.search(r"retry in ([\d.]+)s", msg)
                    wait_s = float(m.group(1)) + 1 if m else 5.0
                    if wait_s <= 15:  # chờ được thì chờ, tránh treo UI quá lâu
                        time.sleep(wait_s)
                        continue  # thử lại đúng model này 1 lần nữa
                break  # lỗi khác 429, hoặc đã retry rồi -> chuyển sang model kế tiếp
        if answer_text is not None:
            break

    if answer_text is None:
        if last_err and ("429" in str(last_err) or "RESOURCE_EXHAUSTED" in str(last_err)):
            return ("⏳ The AI is rate-limited (Gemini free tier: only 5–15 "
                     "requests/minute). Please wait about 30 seconds and ask again."), None
        return f"⚠️ AI request failed (tried {len(ASTRO_AI_MODEL_CANDIDATES)} models): {last_err}", None

    # Tách dòng "[[PICK:N]]" ở cuối câu trả lời — đây là chỉ số (ẩn, không hiển thị
    # cho user) cho biết AI đã chọn CANDIDATE NÀO (trong best/alternatives do tool
    # trả về) làm đề xuất số 1 trong câu trả lời. Nhờ vậy bản đồ/lịch sẽ đồng bộ
    # ĐÚNG với địa điểm + đêm mà AI thực sự nêu là ưu tiên, thay vì luôn mặc định
    # lấy "best" theo thuật toán (có thể khác với lựa chọn AI trình bày, ví dụ khi
    # AI cân nhắc thêm các tiêu chí user vừa nêu như "chỉ tính đất liền").
    # Tách "[[SHOW:i,j,k]]" (ẩn) — danh sách địa điểm AI thực sự nêu tên → vẽ vòng tròn
    # nhấp nháy trên bản đồ. Phải tách TRƯỚC [[PICK:N]] vì PICK phải nằm ở cuối câu.
    show_idx = None
    _show_match = re.search(r"\[\[SHOW:([\d,\s]*)\]\]", answer_text)
    if _show_match:
        show_idx = [int(x) for x in re.findall(r"\d+", _show_match.group(1))]
        answer_text = (answer_text[:_show_match.start()] + answer_text[_show_match.end():]).rstrip()

    pick_idx = None
    _pick_match = re.search(r"\[\[PICK:(-?\d+)\]\]\s*$", answer_text.strip())
    if _pick_match:
        pick_idx = int(_pick_match.group(1))
        answer_text = answer_text[:_pick_match.start()].rstrip()

    # Lưu lịch sử cho lượt hỏi sau (chỉ text, không lưu tool-call nội bộ)
    st.session_state.astro_ai_history = contents + [
        {"role": "model", "parts": [{"text": answer_text}]}
    ]

    # ── Vòng tròn nhấp nháy + bảng tóm tắt: các địa điểm AI nêu (theo [[SHOW]]); thiếu thẻ →
    # tất cả candidate của tool. pick = -1 (AI báo không có địa điểm nào) mà không có SHOW → không vẽ.
    _shown = []
    _rd = last_result["data"]
    if _rd and not (pick_idx == -1 and show_idx is None):
        _cands = [_rd] if "lat" in _rd else \
                 [c for c in [_rd.get("best")] + list(_rd.get("alternatives", [])) if c]
        if show_idx is not None:
            _cands = [_cands[i] for i in dict.fromkeys(show_idx) if 0 <= i < len(_cands)]
        _shown = [c for c in _cands if "lat" in c]
    # Ưu tiên đúng các địa điểm AI nêu tên trong câu trả lời (từ mọi lần gọi tool); không khớp được tên nào → như cũ
    _named = [] if (pick_idx == -1 and show_idx is None) else _ai_mentioned_cands(answer_text, all_cands)
    if _named:
        # Gộp với danh sách tool trả về: AI nêu tên hơi khác (gạch nối, rút gọn...) thì vẫn không làm rớt địa điểm khỏi bảng.
        _key = lambda c: (round(c["lat"], 3), round(c["lon"], 3))
        _shown_keys = {_key(c) for c in _shown}
        if _shown and all(_key(c) in _shown_keys for c in _named):
            pass                                  # mọi địa điểm AI nêu đều thuộc kết quả tool → giữ nguyên thứ hạng của tool
        else:
            _have = {_key(c) for c in _named}
            _shown = (_named + [c for c in _shown if _key(c) not in _have])[:5]
    st.session_state._ai_rings = [[c.get("matched_name") or c.get("location_name") or "", c["lat"], c["lon"]]
                                  for c in _shown]
    st.session_state._ai_panel = [_ai_panel_row(c) for c in _shown]
    if _shown:
        # Chỉ giữ MỘT bên: AI vừa ra kết quả trên bản đồ → tắt kết quả của Search Location (như lệnh "off").
        st.session_state._scan_result = None
        st.session_state._scan_best = False
        st.session_state._scan_tonight = False
        st.session_state._scan_fallback_label = None
        st.session_state._scan_scanning = False

    fly_to = None
    data = last_result["data"]
    if data:
        if "lat" in data:
            # Kết quả tool tra cứu 1 địa điểm đơn (check_location_darkness/tonight).
            loc = data
        else:
            # Kết quả scan (best + alternatives, tối đa 3 candidate). Chọn ĐÚNG
            # candidate mà AI đã nêu là "1." trong câu trả lời (theo pick_idx),
            # KHÔNG mặc định lấy "best" nếu AI đã ưu tiên 1 alternative khác.
            candidates = [c for c in [data.get("best")] + list(data.get("alternatives", [])) if c]
            if pick_idx is not None and pick_idx >= 0 and pick_idx < len(candidates):
                loc = candidates[pick_idx]
            elif pick_idx == -1:
                loc = None  # AI chủ động báo không có địa điểm nào để ghim
            else:
                loc = candidates[0] if candidates else None  # fallback nếu thiếu tag

        if loc and "lat" in loc:
            day_off = _ai_cand_day_off(loc)
            fly_to = {
                "lat": loc["lat"], "lon": loc["lon"],
                "name": loc.get("matched_name") or loc.get("location_name"),
                "day_off": max(0, min(6, int(day_off))),
            }

    if _named:      # ghim map/lịch theo địa điểm đầu tiên AI nêu
        _l = _named[0]
        fly_to = {"lat": _l["lat"], "lon": _l["lon"], "name": _l.get("matched_name") or _l.get("location_name"),
                  "day_off": _ai_cand_day_off(_l)}

    return answer_text, fly_to
# ------------------------------------------------------------------------------ (hết KHỐI B)
# ── MKW SCAN — top-50 personal favourite locations ──────────────────────
_MKW_LOCS = _FAV_50

def _run_mkw_scan(start_day=0):
    """Scan from start_day in 7 days, using mkw list (top-50 locations)."""
    _fallback_tiers = Counter()
    for day_off in range(start_day, 7):
        d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
        moon_illum, _ = get_moon_phase_percent(d)
        if moon_illum >= 32:
            continue
        slots = _make_slots_for_offset(_night_base_jst, day_off)
        perfect_locs = []
        for loc_name, loc_coords in _MKW_LOCS:
            lat, lon = loc_coords
            try:
                hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
            except Exception:
                continue
            if not hourly: continue
            frozen = tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in hourly.items())
            try:
                table, _, _, sun_alts, *_ = _build_night_data(
                    lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0)
            except Exception:
                continue
            verdict = _build_night_verdict(table, sun_alts, moon_illum)
            if not verdict: continue
            _fallback_tiers[verdict["tier"]] += 1
            if verdict["tier"] == "PERFECT NIGHT":
                perfect_locs.append((loc_name, loc_coords, verdict))
        if perfect_locs:
            deduped_nc = _dedupe_locs_km([(n, c) for n, c, _ in perfect_locs], km=20)
            _v_map = {n: v for n, c, v in perfect_locs}
            deduped = [(n, c, _v_map.get(n)) for n, c in deduped_nc]
            best = deduped[0]
            return {"loc_name": best[0], "loc_coords": best[1], "verdict": best[2],
                    "moon_illum": moon_illum, "all_locs": deduped,
                    "day_off": day_off, "date": d, "_is_mkw": True}
    if _fallback_tiers:
        top = _fallback_tiers.most_common(1)[0][0]
        return {"_fallback": True, "_fallback_label": top}
    return None

def _run_mkw_best_scan():
    """Best night in next 7 days across mkw list (top-50)."""
    _TIER_RANK = {"PERFECT NIGHT": 2, "GOOD STARRY NIGHT": 1}
    candidates = []
    _fallback_tiers = Counter()
    for day_off in range(0, 7):
        d = (_night_base_jst + timedelta(days=day_off)).replace(tzinfo=None)
        moon_illum, _ = get_moon_phase_percent(d)
        if moon_illum >= 41.5: continue
        is_weekend = d.weekday() in _WEEKEND_DAYS
        slots = _make_slots_for_offset(_night_base_jst, day_off)
        for loc_name, loc_coords in _MKW_LOCS:
            lat, lon = loc_coords
            try:
                hourly, _, utc_off, _, _ = fetch_weather_7days(lat, lon, st.session_state.weather_source)
            except Exception:
                continue
            if not hourly: continue
            frozen = tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in hourly.items())
            try:
                table, _, _, sun_alts, *_ = _build_night_data(
                    lat, lon, slots, frozen, st.session_state.weather_source, utc_off / 3600.0)
            except Exception:
                continue
            verdict = _build_night_verdict(table, sun_alts, moon_illum)
            if not verdict: continue
            _fallback_tiers[verdict["tier"]] += 1
            rank = _TIER_RANK.get(verdict["tier"], 0)
            if rank == 0: continue
            streak = verdict.get("good_hours", 0)
            candidates.append((-rank, not is_weekend, -streak, day_off, loc_name, loc_coords, verdict, moon_illum))
    if not candidates:
        if _fallback_tiers:
            return {"_fallback": True, "_fallback_label": _fallback_tiers.most_common(1)[0][0]}
        return None
    candidates.sort(key=lambda x: x[:4])
    seen = []; results = []
    for row in candidates:
        _, _, _, day_off, loc_name, loc_coords, verdict, moon_illum = row
        if all(abs(loc_coords[0]-s[1][0]) > 0.5 or abs(loc_coords[1]-s[1][1]) > 0.5 for s in seen):
            results.append((loc_name, loc_coords, verdict, day_off, moon_illum))
            seen.append((loc_name, loc_coords))
        if len(results) >= 3: break
    if not results: return None
    best = results[0]
    return {"loc_name": best[0], "loc_coords": best[1], "verdict": best[2],
            "moon_illum": best[4],
            "all_locs": [(r[0], r[1], r[2]) for r in results],
            "day_off": best[3],
            "date": (_night_base_jst + timedelta(days=best[3])).replace(tzinfo=None),
            "top3": [((_night_base_jst + timedelta(days=r[3])).replace(tzinfo=None), r[3], r[0], r[1], r[2], r[4],
                      (_night_base_jst + timedelta(days=r[3])).weekday() in _WEEKEND_DAYS) for r in results],
            "_is_best": True, "_is_mkw": True}

# ── GREAT NIGHT SCAN EXECUTION — chạy ngay khi _scan_scanning=True ─────────
# Thực hiện scan TRƯỚC khi map render → sau khi scan xong, rerun lần 2 mới vẽ banner.
# Spinner cũ (st.spinner ngoài map) đã bị xóa — "Scanning..." hiện bên trong map
# qua overlay bottom-left (xem phần banner bên dưới).
if st.session_state._scan_scanning:
    st.session_state._scan_scanning = False
    _region = st.session_state._scan_region
    if _region == "__mkw__":
        if st.session_state._scan_best:
            _scan_res = _run_mkw_best_scan()
        else:
            _scan_res = _run_mkw_scan(start_day=st.session_state._scan_days)
    elif st.session_state._scan_tonight:
        _scan_res = _run_tonight_scan(region=_region)
    elif st.session_state._scan_best:
        _scan_res = _run_best_scan(region=_region)
    else:
        _start = st.session_state._scan_days
        _scan_res = _run_great_night_scan(start_day=_start, region=_region)
    _is_fallback_only = isinstance(_scan_res, dict) and _scan_res.get("_fallback")
    if _is_fallback_only:
        st.session_state._scan_result = "none"
        st.session_state._scan_fallback_label = _scan_res.get("_fallback_label", "unsettled weather")
        # ── Fly map + move pin to region representative city ──────────────────────
        _fb_region = st.session_state._scan_region
        if _fb_region in _REGION_MAP_CENTER:
            _fb_lat, _fb_lon, _fb_zoom = _REGION_MAP_CENTER[_fb_region]
            _fb_city_name = _REGION_CITY_NAME.get(_fb_region, _REGION_LABELS.get(_fb_region, _fb_region))
            st.session_state.lat             = _fb_lat
            st.session_state.lon             = _fb_lon
            st.session_state.map_center      = [_fb_lat, _fb_lon]
            st.session_state.zoom            = _fb_zoom
            st.session_state._need_fly_zoom  = _fb_zoom
            st.session_state.location_name   = _fb_city_name
            st.session_state.is_custom_point = True
            st.session_state.day_offset      = 0
            st.session_state.sel_date        = date_options[0]
            st.session_state._need_fly       = True
            st.session_state._last_tip       = None
            st.session_state._skip_prefetch  = True
    elif _scan_res is None:
        st.session_state._scan_result = "none"
        st.session_state._scan_fallback_label = "unsettled weather"
        # Fly map + move pin to region center even when no data at all
        _fb_region = st.session_state._scan_region
        if _fb_region in _REGION_MAP_CENTER:
            _fb_lat, _fb_lon, _fb_zoom = _REGION_MAP_CENTER[_fb_region]
            _fb_city_name = _REGION_CITY_NAME.get(_fb_region, _REGION_LABELS.get(_fb_region, _fb_region))
            st.session_state.lat             = _fb_lat
            st.session_state.lon             = _fb_lon
            st.session_state.map_center      = [_fb_lat, _fb_lon]
            st.session_state.zoom            = _fb_zoom
            st.session_state._need_fly_zoom  = _fb_zoom
            st.session_state.location_name   = _fb_city_name
            st.session_state.is_custom_point = True
            st.session_state.day_offset      = 0
            st.session_state.sel_date        = date_options[0]
            st.session_state._need_fly       = True
            st.session_state._last_tip       = None
            st.session_state._skip_prefetch  = True
    else:
        st.session_state._scan_result = _scan_res
        st.session_state._scan_fallback_label = None

    # ── Apply kết quả 1st vào session state → map + table cập nhật ngay ──────
    # Giống hệt Priority 1 (click sao): set lat/lon, location_name, day_offset,
    # sel_date, map_center, _need_fly để map bay đến địa điểm + ngày kết quả 1st.
    if _scan_res is not None and not _is_fallback_only:
        _r1_name   = _scan_res["loc_name"]
        _r1_coords = _scan_res["loc_coords"]
        _r1_dayoff = _scan_res.get("day_off", 0)
        st.session_state.lat             = _r1_coords[0]
        st.session_state.lon             = _r1_coords[1]
        st.session_state.map_center      = [_r1_coords[0], _r1_coords[1]]
        st.session_state.location_name   = _r1_name
        st.session_state.is_custom_point = False
        st.session_state.day_offset      = _r1_dayoff
        st.session_state.sel_date        = date_options[_r1_dayoff]
        st.session_state._need_fly       = True
        st.session_state._last_tip       = None
        st.session_state._skip_prefetch  = True

    st.rerun()

# ── MAP ───────────────────────────────────────────────────────────────────────
# Add top margin so the in-map tile buttons are not obscured by Streamlit toolbar
st.markdown("<div style='margin-top:38px'></div>", unsafe_allow_html=True)

# ── MAP tile switcher — ASCII keys only, no emoji in any string passed to folium ──
_TILE_SAT_URL  = 'https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}'

if st.session_state.map_tile not in ("satellite", "himawari", "windy"):
    st.session_state.map_tile = "himawari"

# ==============================================================================
# KHỐI C (v7 — bản sửa đúng) — xoá sạch KHỐI C cũ, dán nguyên khối này vào,
# ngay trước dòng "m = folium.Map(".
#
# So với bản trước: GIỮ NGUYÊN kích thước chatbox đã "vừa mắt" (không dùng
# :has(), không set height cho container kết quả), CHỈ thêm đúng 1 dòng
# "flex-direction: row !important;" để sửa lệch nút gửi — vì hàng chứa
# textarea + nút gửi mặc định có thể là flex-direction: column, khiến
# align-items: center chỉ canh giữa theo chiều NGANG chứ không phải dọc.
# ==============================================================================

# --- CSS: chatbox gọn (bản đã "vừa mắt"), chỉ thêm flex-direction: row để
# sửa lệch nút gửi, ẩn toolbar Streamlit ---
st.markdown(
    """
    <style>
    /* 1. ẨN TOOLBAR STREAMLIT (không ẩn được thanh Share/Star/Edit/GitHub
    của Streamlit Community Cloud — thanh đó nằm ngoài DOM app). */
    [data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {
        display: none !important;
        visibility: hidden !important;
    }

    /* 2. KHUNG CHAT_INPUT */
    div[data-testid="stChatInput"] {
        padding: 0 !important;
        min-height: unset !important;
        margin-bottom: 0px !important;
    }

    div[data-testid="stChatInput"] > div {
        min-height: 38px !important;
        height: 38px !important;
        padding: 0 8px 0 12px !important;
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: space-between !important;
    }

    div[data-testid="stChatInput"] textarea {
        min-height: 24px !important;
        height: 24px !important;
        max-height: 24px !important;
        padding: 0 !important;
        margin-top: 2px !important;
        margin-bottom: 0 !important;
        font-size: 13px !important;
        line-height: 24px !important;
        resize: none !important;
        overflow: hidden !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder {
        color: #888888 !important;
        opacity: 0.8 !important;
    }

    div[data-testid="stChatInput"] button {
        position: static !important;
        top: auto !important;
        bottom: auto !important;
        right: auto !important;
        height: 26px !important;
        width: 26px !important;
        min-height: 26px !important;
        min-width: 26px !important;
        padding: 0 !important;
        margin: 0 !important;
        align-self: center !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    /* 3. KHUNG HIỂN THỊ KẾT QUẢ */
    div[class*="st-key-astro_ai_answer_box"] {
        min-height: auto !important;
        height: auto !important;
        padding: 14px 16px !important;
        margin-top: -10px !important;
    }
    div[class*="st-key-astro_ai_answer_box"] p,
    div[class*="st-key-astro_ai_answer_box"] li,
    div[class*="st-key-astro_ai_answer_box"] span,
    div[class*="st-key-astro_ai_answer_box"] div {
        font-size: 13px !important;
        line-height: 1.5 !important;
        margin-top: 0 !important;
        margin-bottom: 0.4rem !important;
    }
    div[class*="st-key-astro_ai_answer_box"] ol,
    div[class*="st-key-astro_ai_answer_box"] ul {
        padding-left: 1.2rem !important;
        margin-top: 0.3rem !important;
        margin-bottom: 0.4rem !important;
    }
    div[class*="st-key-astro_ai_answer_box"] *:last-child {
        margin-bottom: 0 !important;
    }

    /* New Chat: nút Streamlit gốc bị ẩn; nút hiển thị (.nc-btn) do JS chèn vào trong chatbox, cạnh nút gửi */
    .st-key-astro_newchat_btn,
    [data-testid="stElementContainer"]:has(> .st-key-astro_newchat_btn),
    [data-testid="stLayoutWrapper"]:has(> .st-key-astro_newchat_btn) { display: none !important; }
    .nc-btn {
        flex: 0 0 auto; width: 26px; height: 26px; margin: 0 4px 0 0; padding: 0;
        display: inline-flex; align-items: center; justify-content: center;
        border: none; border-radius: 8px; background: transparent; color: #94a3b8; cursor: pointer;
        transition: color .2s ease, background .2s ease;
    }
    .nc-btn:hover { color: #38bdf8; background: rgba(56,189,248,.14); }
    .nc-btn:active { transform: none; }
    .nc-btn svg { width: 16px; height: 16px; fill: currentColor; pointer-events: none; }
    div[data-testid="stChatInput"] textarea {
        padding-right: 8px !important;
        color: #f8fafc !important; -webkit-text-fill-color: #f8fafc !important; caret-color: #f8fafc !important;
    }
    div[data-testid="stChatInput"] textarea::placeholder { color: #fde68a !important; -webkit-text-fill-color: #fde68a !important; opacity: 1 !important; }
    div[class*="st-key-astro_ai_answer_box"] p,
    div[class*="st-key-astro_ai_answer_box"] li,
    div[class*="st-key-astro_ai_answer_box"] strong,
    div[class*="st-key-astro_ai_answer_box"] em,
    div[class*="st-key-astro_ai_answer_box"] h1,
    div[class*="st-key-astro_ai_answer_box"] h2,
    div[class*="st-key-astro_ai_answer_box"] h3,
    div[class*="st-key-astro_ai_answer_box"] h4,
    div[class*="st-key-astro_ai_answer_box"] span:not(.mkw-x),
    div[class*="st-key-astro_ai_answer_box"] [data-testid="stMarkdownContainer"],
    div[class*="st-key-astro_ai_answer_box"] [data-testid="stCaptionContainer"] { color: #f8fafc !important; }
    div[class*="st-key-astro_ai_answer_box"] a { color: #38bdf8 !important; }
    div[class*="st-key-astro_ai_answer_box"] code { color: #fde68a !important; background: rgba(148,163,184,.16) !important; }
    div[data-testid="stChatInput"] > div {
        border-radius: 12px !important;
        border: 1.5px solid rgba(251,191,36,.85) !important;
        transition: border-color .2s ease, box-shadow .2s ease;
    }
    div[data-testid="stChatInput"] > div:focus-within {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 3px rgba(56,189,248,.18) !important;
    }
    /* Ô chat luôn 1 dòng: chữ gợi ý dài (câu hỏi trước) bị cắt "…" thay vì xuống 2-3 dòng khi click */
    div[data-testid="stChatInput"] textarea::placeholder {
        white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important;
    }
    div[data-testid="stChatInput"] textarea:placeholder-shown {
        white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important;
    }
    div[data-testid="stChatInput"] > div { max-height: 38px !important; flex-wrap: nowrap !important; }
    div[data-testid="stChatInput"] div:has(> textarea),
    div[data-testid="stChatInput"] [data-baseweb="textarea"],
    div[data-testid="stChatInput"] [data-baseweb="base-input"] {
        height: 26px !important; min-height: 0 !important; max-height: 26px !important;
    }
    /* Không cho Streamlit chuyển sang kiểu 2 tầng (ô nhập ở trên, nút ở dưới) → luôn 1 hàng */
    div[data-testid="stChatInput"] > div > div {
        flex-direction: row !important; flex-wrap: nowrap !important; align-items: center !important;
        width: 100% !important; height: 28px !important; max-height: 28px !important;
    }
    div[data-testid="stChatInput"] > div > div > div:has(textarea) {
        flex: 1 1 0 !important; width: auto !important; min-width: 0 !important;
    }
    div[data-testid="stChatInput"] > div > div > div:has(button) {
        flex: 0 0 auto !important; width: auto !important; margin-left: auto !important;
    }
    /* Có nội dung nhập: cho xuống dòng, ô cao dần (tối đa ~6 dòng) để thấy hết câu */
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) > div,
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) > div > div,
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) div:has(> textarea),
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) [data-baseweb="textarea"],
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) [data-baseweb="base-input"] {
        height: auto !important; min-height: 36px !important; max-height: 140px !important;
    }
    div[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) > div > div { align-items: flex-end !important; }
    div[data-testid="stChatInput"] textarea:not(:placeholder-shown) {
        min-height: 24px !important; max-height: 126px !important;
        line-height: 24px !important; white-space: pre-wrap !important; overflow-y: auto !important; padding: 0 !important; margin-top: 0 !important;
    }
    /* Ẩn khung kết quả trống khi chưa có câu trả lời */
    div[class*="st-key-astro_ai_answer_box"]:not(:has([data-testid="stMarkdownContainer"])):not(:has([data-testid="stCaptionContainer"])) {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- KHUNG CHAT: input trên, khung kết quả bên dưới ---
_placeholder_text = st.session_state.get(
    "astro_last_question",
    "Ask AI: best Milky Way spots & times...",
)

def _astro_ai_close():
    """Nút ✕ của khung kết quả AI: xoá câu trả lời + vòng tròn/bảng AI trên bản đồ."""
    st.session_state.astro_ai_answer = None
    st.session_state._ai_rings = []
    st.session_state._ai_panel = []

_AI_X_HTML = ('<span class="mkw-x" data-close="chat" title="Close" style="float:right;margin:0 0 4px 8px;'
              'pointer-events:auto;cursor:pointer;color:#94a3b8;font-size:14px;line-height:1;">✕</span>')
# --- AI chạy NỀN: bấm ngày/bảng trong lúc AI đang nghĩ không làm script bị huỷ → AI vẫn trả lời xong ---
import threading as _ai_threading
import uuid as _ai_uuid
import builtins as _ai_bi          # script chạy lại = namespace mới → để job ở nơi sống lâu hơn mỗi lần chạy
if not hasattr(_ai_bi, "_ASTRO_AI_JOBS"):
    _ai_bi._ASTRO_AI_JOBS = {}
_AI_JOBS_G = _ai_bi._ASTRO_AI_JOBS
def _ai_start_job(query):
    from streamlit.runtime.scriptrunner import add_script_run_ctx
    jid = _ai_uuid.uuid4().hex
    job = {"done": False, "answer": None, "fly": None, "q": query}
    _AI_JOBS_G[jid] = job
    st.session_state._ai_job_id = jid
    def _w():
        try:
            a, fl = ask_astro_ai(query)
            job["answer"], job["fly"] = a, fl
        except BaseException as _e:      # StopException/RerunException là BaseException
            import traceback as _tb; _tb.print_exc()
            job["answer"], job["fly"] = "⚠️ AI error: %r" % (_e,), None
        finally:
            job["done"] = True
    th = _ai_threading.Thread(target=_w, daemon=True)
    # Bản sao ctx độc lập với lần chạy script hiện tại: khi script bị chạy lại (click ngày...) ctx gốc sẽ ném
    # StopException vào mọi lời gọi cache_data đang chờ → AI chết giữa chừng. Bản sao này không bị "dừng" theo.
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    import copy as _ai_copy
    _c0 = get_script_run_ctx()
    _c2 = _ai_copy.copy(_c0) if _c0 is not None else None
    if _c2 is not None:
        _c2.yield_check = lambda: None
        _c2._enqueue = lambda _m: None
        _ss2 = object.__new__(type(_c0.session_state)); _ss2.__dict__.update(_c0.session_state.__dict__)       # cùng state/lock, nhưng không ném StopException theo lần chạy cũ
        object.__setattr__(_ss2, "_yield_callback", lambda: None)
        _c2.session_state = _ss2
    add_script_run_ctx(th, _c2)
    th.start()

def _ai_wait_fragment():
    job = _AI_JOBS_G.get(st.session_state.get("_ai_job_id"))
    if job is None:
        return
    if job["done"]:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        _c = get_script_run_ctx()
        if _c is not None and getattr(_c, "fragment_ids_this_run", None):
            st.rerun()          # app scope: script chính sẽ nhận kết quả
    st.markdown('<style>@keyframes ai-wait-blink{0%,100%{opacity:1}50%{opacity:.25}}'
        '[data-stale="true"]{opacity:1 !important;transition:none !important;}</style>'
        '<div style="color:#facc15;font-weight:600;font-size:14px;animation:ai-wait-blink 2.4s ease-in-out infinite;">⏳ AI is checking the weather & locations...</div>',
        unsafe_allow_html=True)

_ai_panel = st.container(key="astro_ai_panel")
with _ai_panel:
    with st.container(key="astro_newchat_btn"):
        if st.button("", key="astro_new_chat", icon=":material/edit_square:", help="New chat"):
            st.session_state.astro_ai_history = []
            st.session_state.astro_ai_answer = None
            st.session_state.astro_last_question = "Ask AI: best Milky Way spots & times..."
            st.session_state.astro_last_processed_query = None
            st.session_state._ai_job_id = None
            st.session_state._ai_rings = []
            st.session_state._ai_panel = []
            st.rerun()
    _ai_question = st.chat_input(
        placeholder=_placeholder_text,
        key="astro_ai_input",
    )

    _astro_chat_box = st.container(border=True, key="astro_ai_answer_box")
    with _astro_chat_box:
        _answer_slot = st.empty()
        if st.session_state.get("_ai_job_id") in _AI_JOBS_G:
            with _answer_slot.container():
                st.fragment(run_every=1.5)(_ai_wait_fragment)()
        elif st.session_state.get("astro_ai_answer"):
            _answer_slot.markdown(_AI_X_HTML + st.session_state.astro_ai_answer, unsafe_allow_html=True)


# ── TẢI SONG SONG dữ liệu của địa điểm đang chọn ───────────────────────────────────────
# Trước đây thời tiết → nhiệt độ → Nippon Kishou được gọi LẦN LƯỢT (thời gian cộng dồn).
# Nay bắt đầu cùng lúc, ngay trước khi dựng map; đoạn dưới gọi lại đúng hàm đó sẽ lấy từ cache
# (nếu chưa tải xong thì cache_data cho chờ, không gọi API lần hai).
def _run_in_thread(fn, *args):
    import threading
    from streamlit.runtime.scriptrunner import add_script_run_ctx
    def _job():
        try:
            fn(*args)
        except Exception:
            pass          # lỗi: chỗ dùng thật sẽ tự gọi lại và xử lý như cũ
    th = threading.Thread(target=_job, daemon=True)
    add_script_run_ctx(th)
    th.start()

def _prefetch_selected_location():
    la, lo = st.session_state.lat, st.session_state.lon
    la3, lo3 = round(float(la), 3), round(float(lo), 3)
    _run_in_thread(_fetch_weather_raw, la, lo)
    _run_in_thread(_current_temp, la3, lo3)
    if (st.session_state.weather_source == "🔀 Blend (JMA&ECMWF)"
            and st.session_state.get("star_mode", "both") != "model"
            and st.session_state.day_offset < 3):
        _run_in_thread(_nk_raw, la3, lo3)

_prefetch_selected_location()

# ── Folium map — location/zoom từ session state (key cố định → không recreate) ──
# prefer_location=False: KHÔNG reset vị trí camera khi rerun — chỉ set lần đầu.
# Điều này là chìa khoá giúp pan/zoom mượt: Streamlit không can thiệp vào
# camera position sau mỗi rerun.
m = folium.Map(
    keyboard=False,       # Leaflet gọi container.focus() khi mousedown → trình duyệt cuộn TRANG để lộ map → click lệch khi map bị che 1 phần
    location=st.session_state.map_center,
    zoom_start=st.session_state.zoom,
    tiles=None,           # không load tile mặc định; tile được inject qua JS bên dưới
    zoom_control=False,   # nút +/− do _SearchControl thêm ở góc trên-phải
    prefer_canvas=True,   # dùng Canvas renderer → ít DOM node hơn, scroll mượt hơn
)

# ── Tile layers (chỉ để JS switchTile có thể gọi; không load ngay) ──
# (Street tab removed. OpenRailwayMap is now added by JS only in Satellite mode.)

# ── Combined BottomRight control: [📍 Label  LPM] + [Windy|Satellite|Himawari] ──
# Gộp thành một control duy nhất (column) để kiểm soát khoảng cách chính xác.
from folium import MacroElement
from jinja2 import Template

_lpm_url = (f"https://lightpollutionmap.app/"
            f"?lat={st.session_state.lat:.4f}&lng={st.session_state.lon:.4f}&zoom=10")

_COMBINED_CTRL_TEMPLATE = Template("""
{% macro script(this, kwargs) %}
(function(){
  // ── localStorage keys ─────────────────────────────────────────────────────
  var LS_TILE   = 'astro_map_tile';
  var LS_W_LAT  = 'astro_windy_lat';
  var LS_W_LON  = 'astro_windy_lon';
  var LS_W_ZOOM = 'astro_windy_zoom';

  // ── Windy defaults (Kanto, zoom 7) ────────────────────────────────────────
  var _W_DEF_LAT  = 35.80;
  var _W_DEF_LON  = 139.50;
  var _W_DEF_ZOOM = 7;

  function _lsGet(k, def) {
    try { var v = localStorage.getItem(k); return (v !== null) ? v : def; } catch(e) { return def; }
  }
  function _lsSet(k, v) { try { localStorage.setItem(k, String(v)); } catch(e){} }

  var _windyOverlay = _lsGet('astro_windy_overlay', 'rain');
  try {   // overlay Windy mặc định đổi theo ngày: Rain ↔ Clouds (user chọn tay trong ngày thì giữ)
    var _dd = new Date(), _dn = Math.floor(Date.UTC(_dd.getFullYear(), _dd.getMonth(), _dd.getDate()) / 86400000);
    if (_lsGet('astro_windy_overlay_day', '') !== String(_dn)) { _windyOverlay = ['rain', 'clouds'][_dn % 2]; _lsSet('astro_windy_overlay', _windyOverlay); _lsSet('astro_windy_overlay_day', _dn); }
  } catch (e) {}
  function _buildWindySrc(lat, lon, zoom) {
    var latStr = parseFloat(lat).toFixed(4);
    var lonStr = parseFloat(lon).toFixed(4);
    return 'https://embed.windy.com/embed2.html'
      + '?lat=' + latStr
      + '&lon=' + lonStr
      + '&detailLat=' + latStr
      + '&detailLon=' + lonStr
      + '&width=650&height=450&zoom=' + Math.round(zoom)
      + '&level=surface&overlay=' + encodeURIComponent(_windyOverlay) + '&product=ecmwf'
      + '&menu=&message=&marker=&calendar=now'
      + '&pressure=&type=map&location=coordinates'
      + '&detail=&metricWind=default&metricTemp=default&radarRange=-1';
  }

  var _windyFrame = null;

  function _ensureWindyFrame(mapEl) {
    if (_windyFrame) return;
    _windyFrame = mapEl.querySelector('#astro-windy-iframe');
    if (_windyFrame) return;
    var lat  = parseFloat(_lsGet(LS_W_LAT,  _W_DEF_LAT));
    var lon  = parseFloat(_lsGet(LS_W_LON,  _W_DEF_LON));
    var zoom = parseInt(  _lsGet(LS_W_ZOOM, _W_DEF_ZOOM), 10);
    _windyFrame = document.createElement('iframe');
    _windyFrame.id  = 'astro-windy-iframe';
    _windyFrame.src = _buildWindySrc(lat, lon, zoom);
    _windyFrame.style.cssText = (
      'position:absolute;top:0;left:0;width:100%;height:100%;'
      + 'border:none;z-index:500;display:none;border-radius:inherit;'
    );
    _windyFrame.setAttribute('allowfullscreen', '');
    _windyFrame.setAttribute('sandbox',
      'allow-scripts allow-same-origin allow-forms allow-popups allow-top-navigation');
    mapEl.style.position = 'relative';
    mapEl.appendChild(_windyFrame);
  }

  window.flyWindy = function(lat, lon, zoom) {
    zoom = zoom || 9;
    _lsSet(LS_W_LAT,  lat);
    _lsSet(LS_W_LON,  lon);
    _lsSet(LS_W_ZOOM, zoom);
    if (_windyFrame) { _windyFrame.src = _buildWindySrc(lat, lon, zoom); }
  };

  // ── Light Map: lightpollutionmap.app Embed chính thức (iframe) ──────────────
  function _buildLpmSrc(lat, lon, zoom) {
    return 'https://lightpollutionmap.app/embed/'
      + '?lat=' + parseFloat(lat).toFixed(6)
      + '&lng=' + parseFloat(lon).toFixed(6)
      + '&zoom=' + Math.round(zoom)
      + '&opacity=60';
  }

  var CombinedCtrl = L.Control.extend({
    options: { position: 'bottomright' },
    onAdd: function(map) {
      // ── Outer column wrapper ───────────────────────────────────────────────
      var col = L.DomUtil.create('div', '');
      col.style.cssText = (
        'display:flex;flex-direction:column;align-items:flex-end;'
        + 'gap:5px;margin-bottom:3px;'
      );
      L.DomEvent.disableClickPropagation(col);
      // Điện thoại (map hẹp): tab nhỏ hơn, 3 khung sát nhau và sát mép phải. Desktop giữ nguyên.
      col.classList.add('astro-br');
      if (!document.getElementById('astro-br-css')) {
        var css = document.createElement('style'); css.id = 'astro-br-css';
        css.textContent = '@media (max-width:600px){'
          + '.leaflet-right .astro-br{margin-right:2px !important;margin-bottom:2px !important;gap:2px !important;}'
          + '.astro-br > div{padding-top:2px !important;padding-bottom:2px !important;}'
          + '.astro-br .astro-tabs{padding:2px 3px !important;gap:2px !important;}'
          + '.astro-br .astro-tabs button{padding:1px 7px !important;font-size:11px !important;line-height:16px !important;}'
          + '.astro-br select{font-size:11px !important;padding:0 2px !important;}'
          + '}';
        document.head.appendChild(css);
      }

      // ── Row 1: 📍 Label + LPM ─────────────────────────────────────────────
      var infoRow = L.DomUtil.create('div', '', col);
      infoRow.style.cssText = (
        'order:3;display:flex;align-items:center;gap:6px;'
        + 'background:rgba(15,23,42,0.07);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);border:1px solid #334155;'
        + 'border-radius:8px;padding:3px 8px;'
        + 'box-shadow:0 2px 8px rgba(0,0,0,0.6);'
      );

      var pin = L.DomUtil.create('span', '', infoRow);
      pin.innerHTML = '&#128205;';
      pin.style.cssText = 'font-size:13px;flex-shrink:0;line-height:1;';

      var loc = L.DomUtil.create('span', '', infoRow);
      loc.textContent = '{{ this.location_name }}';
      loc.style.cssText = 'color:#e2e8f0;font-size:12px;font-weight:600;'
        + 'white-space:nowrap;display:inline-block;max-width:calc(100vw - 130px);overflow:hidden;text-overflow:ellipsis;';

      var a = L.DomUtil.create('a', '', infoRow);
      var _gMapUrl = 'https://www.google.com/maps?q={{ this.lat }},{{ this.lon }}';
      a.href = _gMapUrl;
      a.target = '_blank'; a.rel = 'noopener'; a.title = 'Open in Google Maps';
      a.textContent = 'GoogleMap';
      a.style.cssText = 'display:inline-flex;align-items:center;justify-content:center;'
        + 'background:rgba(34,197,94,0.12);border:1.5px solid rgba(34,197,94,0.45);'
        + 'border-radius:6px;padding:2px 7px;text-decoration:none;'
        + 'color:#86efac;font-size:10px;font-weight:700;'
        + 'transition:background 0.2s;white-space:nowrap;cursor:pointer;flex-shrink:0;';
      a.onmouseover = function(){ a.style.background = 'rgba(34,197,94,0.28)'; };
      a.onmouseout  = function(){ a.style.background = 'rgba(34,197,94,0.12)'; };
      // Cập nhật nhãn + link GoogleMap khi đổi địa điểm (không cần dựng lại map) — gọi từ bridge parent.__astroSel
      window.__astroLabel = function(name, lat, lon) {
        var t = name || '', i = t.indexOf(',');
        loc.textContent = '';
        var head = document.createElement('span');
        head.textContent = i >= 0 ? t.slice(0, i) : t;
        head.style.color = '#facc15';
        loc.appendChild(head);
        if (i >= 0) loc.appendChild(document.createTextNode(t.slice(i)));
        a.href = 'https://www.google.com/maps?q=' + lat + ',' + lon;
      };
      try { var _s0 = window.parent.__astroSel; if (_s0) window.__astroLabel(_s0.name, _s0.lat, _s0.lon); } catch (e) {}

      // ── SCAN trigger — hidden; called by search box with "best <region>", "tonight <region>" ───
      // Sentinel encoding (lat below Mercator max 85.05, always valid click):
      //   lat=89.85 → best <region>   (no day_off needed — always scans 7 days)
      //   lat=89.75 → tonight <region> (no day_off needed — always tonight)
      // lng = 100 + region_idx  (region_idx: 0=hokkaido..8=okinawa, 9=japan)
      var _REGION_IDX = { hokkaido:0, tohoku:1, kanto:2, chubu:3, kansai:4, chugoku:5, shikoku:6, kyushu:7, okinawa:8, japan:9 };
      window._triggerBest = function(region) {
        var idx = (region in _REGION_IDX) ? _REGION_IDX[region] : _REGION_IDX['kanto'];
        map.fire('click', { latlng: L.latLng(89.85, 100 + idx) });
      };
      window._triggerTonight = function(region) {
        var idx = (region in _REGION_IDX) ? _REGION_IDX[region] : _REGION_IDX['kanto'];
        map.fire('click', { latlng: L.latLng(89.75, 100 + idx) });
      };
      // lat=89.65 → "off": tắt banner/ring ngay, không load data
      window._triggerOff = function() {
        map.fire('click', { latlng: L.latLng(89.65, 100 + (Date.now() % 100000) / 1e7) });
      };
      // lat=89.55 → mkw scan  (lng=200+day_off*0.01, day_off=days-1 for days 1-6, 0 for days=0)
      window._triggerMkwScan = function(days) {
        var d = (days >= 1 && days <= 6) ? (days - 1) : 0;
        map.fire('click', { latlng: L.latLng(89.55, 200 + d * 0.01) });
      };
      // lat=89.45 → mkw best
      window._triggerMkwBest = function() {
        map.fire('click', { latlng: L.latLng(89.45, 200) });
      };
      // ── REGION scan trigger — rewritten from scratch, mirrors mkw's pattern exactly ──
      // lat=89.35 → region scan "<region> N" (N=1..6), region_idx in tens place, day_off-1 in hundredths.
      // lng = 300 + region_idx*10 + (N-1)   (region_idx 0-9, N-1 is 0-5 → always fits, no rounding ambiguity)
      window._triggerRegionScan = function(region, n) {
        var idx = (region in _REGION_IDX) ? _REGION_IDX[region] : _REGION_IDX['kanto'];
        var nn = (n >= 1 && n <= 6) ? n : 1;
        var lng = 300 + idx * 10 + (nn - 1);
        map.fire('click', { latlng: L.latLng(89.35, lng) });
      };

      // ── Row 2: Windy | Satellite | Himawari ─────────────────────────────────
      var tileRow = L.DomUtil.create('div', 'astro-tabs', col);
      tileRow.style.cssText = (
        'order:2;display:flex;gap:4px;background:rgba(15,23,42,0.07);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);'
        + 'border:1px solid #334155;border-radius:8px;padding:5px 8px;'
        + 'box-shadow:0 2px 8px rgba(0,0,0,0.6);'
      );

      var tiles = {
        satellite: 'https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}'
      };
      var attrs = { satellite: 'Google Satellite Hybrid' };
      var current = null;
      var ormLayer = null;   // OpenRailwayMap overlay, Satellite mode only
      var btns = {};

      // ── Himawari (JMA) infrared: dark base + labels + short animation ────────
      // Tiles are plain <img> requests, so no CORS problem. The frame list comes
      // from targetTimes_jp.json (fetch); if that fetch is blocked we probe tiles
      // backwards in 10-min steps instead (basetime == validtime for satimg).
      var HIM_BASE   = 'https://www.jma.go.jp/bosai/himawari/data/satimg/';
      var HIM_AREA   = 'jp';
      var HIM_ELEM   = 'B13/TBB';          // infrared (works day and night)
      var HIM_MINZ   = 3;                  // native tile zoom range (upscaled beyond)
      var HIM_MAXZ   = 6;
      var HIM_FRAMES = 8;                  // frames in the loop (10 min apart)
      var HIM_OPAC   = 1.0;    // max by default; adjustable with the slider
      var HIM_CONT   = 1.2;    // cloud contrast (CSS contrast()); 1.0 = original, higher = darker gaps between clouds
      // Base map = NASA VIIRS Black Marble (city lights on black), free, no API key.
      // (Carto basemaps now print "API KEY REQUIRED" over every tile, so Carto is no longer used.)
      var HIM_BASE_PRIMARY  = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png';
      var HIM_BASE_FALLBACK = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_CityLights_2012/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg';
      // CSS filter on the lights layer: contrast>1 kills the faint grey haze and keeps bright cores -> crisper, darker look.
      // Tune here: brightness(0.8-1.2), contrast(1.2-2.0).
      // Gamma curve out = AMP * in^EXP on the lights: EXP>1 darkens the haze/mid-tones, AMP<1 caps the blown-out city cores.
      //   core too bright -> lower HIM_GAMMA_AMP (0.6-0.9)   |   too dim overall -> lower HIM_GAMMA_EXP (1.3-2.2)
      var HIM_GAMMA_AMP = 0.20;
      var HIM_GAMMA_EXP = 1.9;
      (function() {
        if (document.getElementById('him-gamma-svg')) return;
        var d = document.createElement('div');
        d.id = 'him-gamma-svg';
        d.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden;';
        var fn = function(c) { return '<feFunc' + c + ' type="gamma" amplitude="' + HIM_GAMMA_AMP + '" exponent="' + HIM_GAMMA_EXP + '" offset="0"/>'; };
        d.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0"><filter id="him-gamma" color-interpolation-filters="sRGB">'
          + '<feComponentTransfer>' + fn('R') + fn('G') + fn('B') + '</feComponentTransfer></filter></svg>';
        document.body.appendChild(d);
      })();
      var HIM_LIGHT_FILTER = 'url(#him-gamma)';
      // Max zoom in Himawari mode (data is coarse, so deeper zoom is just an enlarged/blurry view).
      var HIM_VIEW_MAXZ = 12;
      // Labels: Esri reference layer (free, no key), designed to overlay dark imagery.
      var HIM_LABELS = 'https://services.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}';
      var PLAY_HTML  = '&#9654;';
      var PAUSE_HTML = '&#10074;&#10074;';
      var himFrames = [], himIdx = 0, himTimer = null, himTok = 0, himPlaying = false;
      var himLabelLayer = null;
      var himNote = '';
      var himBorderLayers = [], himBorderCache = {};
      var HIM_BORDERS = [
        { w: 1.0, o: 0.9, urls: [
          'https://cdn.jsdelivr.net/gh/dataofjapan/land@master/japan.geojson',
          'https://raw.githubusercontent.com/dataofjapan/land/master/japan.geojson' ] },
        { w: 0.9, o: 0.8, urls: [
          'https://cdn.jsdelivr.net/gh/nvkelso/natural-earth-vector@master/geojson/ne_50m_coastline.geojson',
          'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_coastline.geojson' ] }
      ];

      var himRow = L.DomUtil.create('div', '', col);
      himRow.style.cssText = (
        'order:1;display:none;align-items:center;gap:6px;'
        + 'background:rgba(15,23,42,0.07);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);border:1px solid #334155;'
        + 'border-radius:8px;padding:4px 8px;box-shadow:0 2px 8px rgba(0,0,0,0.6);'
      );
      var himPlay = L.DomUtil.create('button', '', himRow);
      himPlay.innerHTML = PLAY_HTML;
      himPlay.title = 'Play / pause the last ~70 min';
      himPlay.style.cssText = (
        'border:none;cursor:pointer;border-radius:5px;padding:2px 9px;'
        + 'font-size:12px;font-weight:700;background:#3b82f6;color:#ffffff;'
      );
      var himLbl = L.DomUtil.create('span', '', himRow);
      himLbl.style.cssText = 'color:#e2e8f0;font-size:11px;font-weight:600;white-space:nowrap;';
      var himSlider = L.DomUtil.create('input', '', himRow);
      himSlider.type = 'range'; himSlider.min = '15'; himSlider.max = '100';
      himSlider.value = String(Math.round(HIM_OPAC * 100));
      himSlider.title = 'IR cloud opacity (lower = see borders better)';
      himSlider.style.cssText = 'display:none;width:70px;height:4px;cursor:pointer;';   // hidden: fixed 100%
      var himContLbl = L.DomUtil.create('span', '', himRow);
      himContLbl.textContent = 'Contrast';
      himContLbl.style.cssText = 'display:none;color:#94a3b8;font-size:10px;font-weight:600;';
      var himCont = L.DomUtil.create('input', '', himRow);
      himCont.type = 'range'; himCont.min = '100'; himCont.max = '300';
      himCont.value = String(Math.round(HIM_CONT * 100));
      himCont.title = 'Cloud contrast (higher = whiter clouds, darker gaps)';
      himCont.style.cssText = 'display:none;width:70px;height:4px;cursor:pointer;';   // hidden: fixed default
      function _himApplyFilter(f) {
        if (!f.layer) return;
        var el = f.layer.getContainer();
        if (el) el.style.filter = 'contrast(' + HIM_CONT + ')';
        if (el) el.style.mixBlendMode = 'screen';
      }
      L.DomEvent.on(himCont, 'input', function() {
        HIM_CONT = (+himCont.value) / 100;
        himFrames.forEach(_himApplyFilter);
      });
      L.DomEvent.disableClickPropagation(himRow);
      L.DomEvent.on(himSlider, 'input', function() {
        HIM_OPAC = (+himSlider.value) / 100;
        if (himFrames[himIdx] && himFrames[himIdx].layer) himFrames[himIdx].layer.setOpacity(HIM_OPAC);
      });

      function _p2(n) { return (n < 10 ? '0' : '') + n; }

      // 'yyyymmddhhmmss' (UTC) -> 'MM/DD HH:mm JST'
      function _himFmt(v) {
        var d = new Date(Date.UTC(+v.slice(0, 4), +v.slice(4, 6) - 1, +v.slice(6, 8), +v.slice(8, 10), +v.slice(10, 12)));
        d = new Date(d.getTime() + 9 * 3600 * 1000);
        return _p2(d.getUTCMonth() + 1) + '/' + _p2(d.getUTCDate()) + ' '
          + _p2(d.getUTCHours()) + ':' + _p2(d.getUTCMinutes()) + ' JST';
      }
      function _himUtcStamp(ms) {
        var d = new Date(ms);
        return d.getUTCFullYear() + _p2(d.getUTCMonth() + 1) + _p2(d.getUTCDate())
          + _p2(d.getUTCHours()) + _p2(d.getUTCMinutes()) + '00';
      }
      function _himUrl(f) {
        return HIM_BASE + f.b + '/' + HIM_AREA + '/' + f.v + '/' + HIM_ELEM + '/{z}/{x}/{y}.jpg';
      }

      function _himParse(j) {
        var out = [];
        if (!Array.isArray(j)) return out;
        j.forEach(function(x) {
          if (x && x.basetime && x.validtime) out.push({ b: String(x.basetime), v: String(x.validtime) });
        });
        out.sort(function(a, b) { return a.v < b.v ? -1 : (a.v > b.v ? 1 : 0); });
        var ded = [];
        out.forEach(function(x) {
          if (ded.length && ded[ded.length - 1].v === x.v) { ded[ded.length - 1] = x; } else { ded.push(x); }
        });
        return ded.slice(-HIM_FRAMES);
      }

      // Fallback: find the newest frame by loading a Japan tile (z5 x28 y12), 10-min steps back.
      function _himProbe(cb) {
        var step = 10 * 60 * 1000;
        var t = Math.floor((Date.now() - 10 * 60 * 1000) / step) * step;
        var tries = 0;
        function next() {
          if (tries++ > 12) { cb([]); return; }
          var v = _himUtcStamp(t);
          var img = new Image();
          img.onload = function() {
            var out = [];
            for (var k = HIM_FRAMES - 1; k >= 0; k--) {
              var vv = _himUtcStamp(t - k * step);
              out.push({ b: vv, v: vv });
            }
            cb(out);
          };
          img.onerror = function() { t -= step; next(); };
          img.src = HIM_BASE + v + '/' + HIM_AREA + '/' + v + '/' + HIM_ELEM + '/5/28/12.jpg';
        }
        next();
      }

      function _himLoadTimes(cb) {
        var finished = false;
        function done(list) { if (finished) return; finished = true; cb(list); }
        function fallback() { _himProbe(done); }
        try {
          fetch(HIM_BASE + 'targetTimes_' + HIM_AREA + '.json', { cache: 'no-store' })
            .then(function(r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
            .then(function(j) {
              var l = _himParse(j);
              if (l.length) { done(l); } else { fallback(); }
            })
            .catch(fallback);
        } catch (e) { fallback(); }
      }

      function _himEnsure(f) {
        if (f.layer) return;
        f.layer = L.tileLayer(_himUrl(f), {
          opacity: 0, minNativeZoom: HIM_MINZ, maxNativeZoom: HIM_MAXZ, maxZoom: 19,
          zIndex: 5, attribution: 'JMA'
        });
        f.layer.addTo(map);
        _himApplyFilter(f);
      }
      function _himShow(i) {
        himIdx = i;
        himFrames.forEach(function(f, k) {
          if (f.layer) f.layer.setOpacity(k === i ? HIM_OPAC : 0);
        });
        himLbl.textContent = (window.innerWidth < 420 ? 'Himawari IR  ' : 'JMA Himawari IR  ') + _himFmt(himFrames[i].v) + himNote;
      }
      // Base layer = city lights (always on). If the primary Black Marble tiles all fail, fall back to CityLights 2012.
      function _himBaseLayer() {
        var oks = 0, errs = 0, swapped = false;
        var lyr = L.tileLayer(HIM_BASE_PRIMARY, {
          maxNativeZoom: 8, maxZoom: 19, zIndex: 1, attribution: 'NASA GIBS / VIIRS Black Marble'
        });
        lyr.on('tileload', function() { oks++; });
        lyr.on('tileerror', function() {
          errs++;
          if (!swapped && oks === 0 && errs >= 4) { swapped = true; lyr.setUrl(HIM_BASE_FALLBACK); }
        });
        return lyr;
      }
      function _himStop() {
        himPlaying = false;
        if (himTimer) { clearTimeout(himTimer); himTimer = null; }
        himPlay.innerHTML = PLAY_HTML;
      }
      function _himCleanup() {
        himTok++;
        _himStop();
        himFrames.forEach(function(f) { if (f.layer) { map.removeLayer(f.layer); } });
        himFrames = [];
        if (himLabelLayer) { map.removeLayer(himLabelLayer); himLabelLayer = null; }
        map.setMaxZoom(19);   // undo the Himawari zoom cap
        himBorderLayers.forEach(function(l) { map.removeLayer(l); });
        himBorderLayers = [];
        himNote = '';
        himRow.style.display = 'none';
      }
      function _himFetchFirst(urls, cb) {
        var i = 0;
        (function next() {
          if (i >= urls.length) { cb(null); return; }
          var u = urls[i++];
          if (himBorderCache[u]) { cb(himBorderCache[u]); return; }
          try {
            fetch(u).then(function(r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
              .then(function(j) { himBorderCache[u] = j; cb(j); })
              .catch(next);
          } catch (e) { next(); }
        })();
      }
      // Vector borders (prefectures + coastlines) drawn ABOVE the cloud tiles.
      function _himBorders(tok) {
        if (!map.getPane('himBorders')) {
          var pn = map.createPane('himBorders');
          pn.style.zIndex = 250;
          pn.style.pointerEvents = 'none';
        }
        var okCount = 0, doneCount = 0;
        HIM_BORDERS.forEach(function(src) {
          _himFetchFirst(src.urls, function(data) {
            doneCount++;
            if (tok === himTok && data) {
              var lyr = L.geoJSON(data, {
                pane: 'himBorders', interactive: false,
                style: { color: '#f8fafc', weight: src.w, opacity: src.o, fill: false }
              });
              lyr.addTo(map);
              himBorderLayers.push(lyr);
              okCount++;
            }
            if (tok === himTok && doneCount === HIM_BORDERS.length && okCount === 0) {
              himNote = '  (no border data)';
              if (himFrames[himIdx]) _himShow(himIdx);
            }
          });
        });
      }

      // Auto-loop: 600 ms per frame, 1.8 s pause on the newest frame, then restart.
      function _himStart(from) {
        if (!himFrames.length) return;
        himPlaying = true;
        himPlay.innerHTML = PAUSE_HTML;
        himFrames.forEach(function(f) { _himEnsure(f); });
        var tok = himTok;
        var i = from || 0;
        var last = himFrames.length - 1;
        _himShow(i);
        function tick() {
          if (!himPlaying || tok !== himTok) return;
          i = (i + 1) % himFrames.length;
          _himShow(i);
          himTimer = setTimeout(tick, i === last ? 1800 : 600);
        }
        himTimer = setTimeout(tick, 1200);   // let the extra frames load their tiles first
      }

      function _himEnter() {
        himRow.style.display = 'none';  // ẩn khung "Himawari IR ..." (animation vẫn chạy mặc định)
        himLbl.textContent = 'JMA Himawari IR  loading...';
        himLabelLayer = L.tileLayer(HIM_LABELS, { maxZoom: 19, zIndex: 10, opacity: 0.9 });
        himLabelLayer.addTo(map);
        var tok = ++himTok;
        _himBorders(tok);
        _himLoadTimes(function(list) {
          if (tok !== himTok) return;
          if (!list.length) { himLbl.textContent = 'Himawari: no data'; return; }
          himFrames = list.map(function(t) { return { b: t.b, v: t.v, layer: null }; });
          _himStart(0);
        });
      }

      L.DomEvent.on(himPlay, 'click', function() {
        if (!himFrames.length) return;
        if (himPlaying) { _himStop(); return; }
        _himStart(himIdx);
      });

      // ── Auto-refresh: đọc lại targetTimes mỗi 5 phút (và khi quay lại tab/cửa sổ) để bản đồ mở lâu
      // vẫn hiện khung mây mới nhất. Chỉ thay khung khi có ảnh MỚI HƠN; tái dùng layer của khung còn lại.
      var HIM_REFRESH_MS = 5 * 60 * 1000;
      var himLastRef = 0;
      function _himRefresh(force) {
        if (!himFrames.length) return;                        // không ở tab Himawari / đang tải lần đầu
        var nowMs = Date.now();
        if (!force && nowMs - himLastRef < 30000) return;     // gộp các sự kiện timer/visibility/focus liên tiếp
        himLastRef = nowMs;
        var tok = himTok;
        _himLoadTimes(function(list) {
          if (tok !== himTok || !list.length || !himFrames.length) return;
          if (list[list.length - 1].v <= himFrames[himFrames.length - 1].v) return;   // chưa có ảnh mới
          var old = {}, keep = {};
          himFrames.forEach(function(f) { old[f.v] = f; });
          var nf = list.map(function(t) {
            var o = old[t.v];
            if (o) { keep[t.v] = 1; return o; }
            return { b: t.b, v: t.v, layer: null };
          });
          himFrames.forEach(function(f) { if (!keep[f.v] && f.layer) { map.removeLayer(f.layer); } });
          var wasPlaying = himPlaying;
          _himStop();
          himFrames = nf;
          himFrames.forEach(function(f) { _himEnsure(f); });
          if (wasPlaying) { _himStart(Math.min(himIdx, himFrames.length - 1)); }
          else { _himShow(himFrames.length - 1); }
        });
      }
      setInterval(function() { _himRefresh(false); }, HIM_REFRESH_MS);
      document.addEventListener('visibilitychange', function() { if (!document.hidden) { _himRefresh(false); } });
      window.addEventListener('focus', function() { _himRefresh(false); });
      window.addEventListener('online', function() { _himRefresh(true); });

      // ── LPM: lightpollutionmap.app làm NỀN (iframe không nhận chuột) ──────────
      // Leaflet vẫn điều khiển pan/zoom/click và vẽ marker (ngôi sao) + vòng tròn phía trên;
      // khi map dừng di chuyển thì nạp lại embed theo tâm/zoom mới (2 iframe luân phiên → không nháy trắng).
      var _curTileMode = null, _lpmVisible = null, _lpmPending = null, _lpmTimer = null;
      function _lpmClear() {
        clearTimeout(_lpmTimer);
        [_lpmVisible, _lpmPending].forEach(function(f) { if (f && f.parentNode) f.parentNode.removeChild(f); });
        _lpmVisible = null; _lpmPending = null;
      }
      // Di chuyển/zoom NỀN LPM theo Leaflet ngay lập tức bằng CSS transform (không chờ tải lại):
      // iframe đang hiển thị biết "tâm+zoom lúc nạp" (_base); mỗi khung hình ta tính độ lệch pixel + tỉ lệ
      // so với view hiện tại của Leaflet rồi áp transform. Khi dừng, nạp iframe mới rồi mới thay.
      function _lpmSync(c, z, anim) {
        var f = _lpmVisible;
        if (!f || !f._base || f._hold) return;
        var pb = map.project(f._base.center, z), pc = map.project(c, z);
        var s = Math.pow(2, z - f._base.zoom);
        f.style.transition = anim ? 'transform 0.25s cubic-bezier(0,0,0.25,1)' : 'none';
        f.style.transform = 'translate(' + (pb.x - pc.x) + 'px,' + (pb.y - pc.y) + 'px) scale(' + s + ')';
      }
      function _lpmShowAt() {
        var c = map.getCenter();
        var isW = (_curTileMode === 'windy');
        var z = Math.max(isW ? 3 : 2, Math.min(isW ? 11 : 18, Math.round(map.getZoom())));
        var src = isW ? _buildWindySrc(c.lat, c.lng, z) : _buildLpmSrc(c.lat, c.lng, z);
        var ref = _lpmPending || _lpmVisible;
        if (ref && ref.getAttribute('data-src') === src) return;
        if (_lpmPending && _lpmPending.parentNode) _lpmPending.parentNode.removeChild(_lpmPending);
        var nf = document.createElement('iframe');
        nf.setAttribute('data-src', src);
        nf._base = { center: c, zoom: z };
        nf.title = isW ? 'Windy' : 'Light Pollution Map';
        nf.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-forms allow-popups');
        nf.style.cssText = ('position:absolute;top:-40%;left:-40%;width:180%;height:180%;border:none;'
          + 'will-change:transform;transform-origin:50% 50%;'
          + 'z-index:1;pointer-events:none;transition:opacity .35s ease;opacity:' + (_lpmVisible ? '0' : '1') + ';');
        nf.onload = function() {
          // Iframe "load" xong thì dữ liệu bản đồ bên trong vẫn đang vẽ → chờ thêm rồi mới thay khung cũ.
          setTimeout(function() {
            if (_lpmPending !== nf) return;
            var old = _lpmVisible;
            _lpmVisible = nf; _lpmPending = null;
            nf.style.opacity = '1';
            _lpmSync(map.getCenter(), map.getZoom(), false);   // bù phần map đã di chuyển trong lúc nạp
            if (old) setTimeout(function() { if (old.parentNode) old.parentNode.removeChild(old); }, 400);
          }, _lpmVisible ? (isW ? 1200 : 500) : 0);
        };
        _lpmPending = nf;
        nf.src = src;
        map.getContainer().appendChild(nf);
      }
      map.on('move', function() {
        if (_curTileMode === 'lightpol' || _curTileMode === 'windy') _lpmSync(map.getCenter(), map.getZoom(), false);
      });
      // Nhảy XA (chọn địa điểm khác): khung cũ bị kéo ra ngoài màn hình sẽ lộ khoảng trắng.
      // → giữ khung cũ che kín map (làm tối + mờ nhẹ để biết đang tải) cho tới khi khung mới sẵn sàng.
      map.on('viewreset', function() {
        var f = _lpmVisible;
        if (!f || !f._base || (_curTileMode !== 'lightpol' && _curTileMode !== 'windy')) return;
        var z = map.getZoom(), size = map.getSize();
        var d = map.project(f._base.center, z).subtract(map.project(map.getCenter(), z));
        var k = Math.pow(2, z - f._base.zoom);
        if (Math.abs(d.x) > size.x * (0.9 * k - 0.5) || Math.abs(d.y) > size.y * (0.9 * k - 0.5)) {
          f._hold = true;
          f.style.transition = 'filter .2s ease';
          f.style.transform = 'none';
          f.style.filter = 'brightness(.55) blur(3px)';
        }
      });
      map.on('zoomanim', function(e) {
        if (_curTileMode === 'lightpol' || _curTileMode === 'windy') _lpmSync(e.center, e.zoom, true);
      });
      map.on('moveend', function() {
        if (_curTileMode === 'lightpol' || _curTileMode === 'windy') { clearTimeout(_lpmTimer); _lpmTimer = setTimeout(_lpmShowAt, 150); }
      });

      function switchTile(mode) {
        var mapEl = map.getContainer();
        var prevMode = _lsGet(LS_TILE, null);
        _curTileMode = mode;
        // ── Disable/enable zoom buttons based on tile mode ─────────────────────
        var zoomIn  = mapEl.querySelector('.leaflet-control-zoom-in');
        var zoomOut = mapEl.querySelector('.leaflet-control-zoom-out');
        var isWindy = false;   // +/- luôn bật: Leaflet điều khiển cả Windy lẫn LPM
        if (zoomIn)  { zoomIn.style.opacity  = isWindy ? '0.35' : '1'; zoomIn.style.pointerEvents  = isWindy ? 'none' : 'auto'; zoomIn.style.cursor  = isWindy ? 'not-allowed' : ''; }
        if (zoomOut) { zoomOut.style.opacity = isWindy ? '0.35' : '1'; zoomOut.style.pointerEvents = isWindy ? 'none' : 'auto'; zoomOut.style.cursor = isWindy ? 'not-allowed' : ''; }
        _himCleanup();
        _lpmClear();
        if (ormLayer) { map.removeLayer(ormLayer); ormLayer = null; }
        if (mode === 'windy') {
          // Windy: nền = embed.windy.com (không nhận chuột); marker của app nằm phía trên
          if (current) { map.removeLayer(current); current = null; }
          map.setMaxZoom(11);
          if (map.getZoom() > 11) map.setZoom(11);
          _lpmShowAt();
        } else if (mode === 'himawari') {
          if (_windyFrame) _windyFrame.style.display = 'none';
          if (current) { map.removeLayer(current); }
          current = _himBaseLayer();
          current.addTo(map);
          var _bc = current.getContainer();
          if (_bc) _bc.style.filter = HIM_LIGHT_FILTER;
          map.setMaxZoom(HIM_VIEW_MAXZ);
          if (map.getZoom() > HIM_VIEW_MAXZ) map.setZoom(HIM_VIEW_MAXZ);
          _himEnter();
        } else if (mode === 'lightpol') {
          // LPM: nền = lightpollutionmap.app (xem phần _lpmShowAt); marker của app nằm phía trên
          if (_windyFrame) _windyFrame.style.display = 'none';
          if (current) { map.removeLayer(current); current = null; }
          map.setMaxZoom(18);
          if (map.getZoom() > 18) map.setZoom(18);
          _lpmShowAt();
        } else {
          if (_windyFrame) _windyFrame.style.display = 'none';
          if (current) { map.removeLayer(current); }
          current = L.tileLayer(tiles[mode], { attribution: attrs[mode], maxZoom: 19 });
          current.addTo(map);
          if (mode === 'satellite') {
            ormLayer = L.tileLayer('https://{s}.tiles.openrailwaymap.org/standard/{z}/{x}/{y}.png',
              { opacity: 0.25, maxZoom: 19, attribution: 'OpenRailwayMap' });
            ormLayer.addTo(map);
          }
        }
        if (windyRow) windyRow.style.display = (mode === 'windy') ? 'flex' : 'none';
        _lsSet(LS_TILE, mode);
        Object.keys(btns).forEach(function(k){
          btns[k].style.background = (k === mode) ? 'rgba(59,130,246,0.55)' : 'transparent';
          btns[k].style.color      = (k === mode) ? '#ffffff' : '#94a3b8';
        });
      }

      ['himawari','satellite','lightpol','windy'].forEach(function(mode){
        var btn = L.DomUtil.create('button', '', tileRow);
        btn.textContent = mode === 'windy' ? 'Windy'
                        : mode === 'lightpol' ? 'LPM'
                        : mode.charAt(0).toUpperCase() + mode.slice(1);
        if (mode === 'lightpol') btn.title = 'Light pollution map (lightpollutionmap.app)';
        btn.style.cssText = 'border:none;cursor:pointer;border-radius:5px;'
          + 'padding:3px 10px;font-size:12px;font-weight:600;'
          + 'transition:background 0.2s,color 0.2s;background:transparent;color:#94a3b8;';
        btns[mode] = btn;
        L.DomEvent.on(btn, 'click', function(){ switchTile(mode); });
      });

      // ── Windy: chọn layer ngay trên app (vì nền Windy không nhận chuột nữa) ──────
      var windyRow = L.DomUtil.create('div', '', col);
      windyRow.style.cssText = 'order:1;display:none;align-items:center;gap:6px;'
        + 'background:none;border:none;padding:0;';
      var wLbl = L.DomUtil.create('span', '', windyRow);
      wLbl.textContent = 'Windy layer';
      wLbl.style.cssText = 'display:none;';
      var _wSel = L.DomUtil.create('select', '', windyRow);
      _wSel.title = 'Windy layer';
      _wSel.style.cssText = 'border:1px solid rgba(255,255,255,0.16);border-radius:8px;color-scheme:dark;'
        + 'background:rgba(15,23,42,0.07);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);color:#e2e8f0;font-size:12px;padding:3px 6px;box-shadow:0 2px 8px rgba(0,0,0,0.35);';
      [['rain','Rain'],['clouds','Clouds'],['wind','Wind'],['temp','Temp']].forEach(function(o) {
        var op = document.createElement('option'); op.value = o[0]; op.textContent = o[1]; _wSel.appendChild(op);
      });
      _wSel.value = _windyOverlay;
      L.DomEvent.disableClickPropagation(_wSel);
      L.DomEvent.on(_wSel, 'change', function() {
        _windyOverlay = _wSel.value;
        _lsSet('astro_windy_overlay', _windyOverlay);
        if (_curTileMode === 'windy') _lpmShowAt();
      });

      map.whenReady(function(){
        // Tab mặc định xoay vòng theo NGÀY (giờ máy người dùng): Himawari → Windy → Satellite → ... ; LPM không bao giờ là mặc định.
        var _d = new Date();
        var _dayN = Math.floor(Date.UTC(_d.getFullYear(), _d.getMonth(), _d.getDate()) / 86400000);
        var _dayDefault = 'windy';
        var saved = _lsGet(LS_TILE, _dayDefault);
        if (['himawari','windy','satellite','lightpol'].indexOf(saved) < 0) saved = _dayDefault;
        // Lần mở trang ĐẦU TIÊN → tab mặc định của hôm nay. Các lần rerun sau (click chọn địa điểm...) giữ nguyên tab user đang xem.
        var _firstLoad = false;
        try { var _P = window.parent; _firstLoad = !_P.__mkwTileInit; _P.__mkwTileInit = true; } catch(e) {}
        if (_firstLoad) saved = _dayDefault;
        switchTile(saved);
      });

      return col;
    }
  });
  new CombinedCtrl().addTo({{ this._parent.get_name() }});
})();
{% endmacro %}
""")

class _CombinedControl(MacroElement):
    def __init__(self, lpm_url, location_name, initial_tile="himawari", lat=35.6895, lon=139.6917):
        super().__init__()
        self._name = '_CombinedControl'
        self._template = _COMBINED_CTRL_TEMPLATE
        self.lpm_url = lpm_url
        self.location_name = location_name
        self.initial_tile = initial_tile
        self.lat = round(lat, 4)
        self.lon = round(lon, 4)

# ── COMBINED CONTROL (Label/GoogleMap on top, Tile switcher below, gap=6px) ────
_CombinedControl(
    lpm_url="",
    location_name="",          # nhãn + link GoogleMap do JS cập nhật (window.__astroLabel)
    initial_tile=st.session_state.map_tile,
).add_to(m)

# ── SEARCH CONTROL — inject location list vào JS, nằm topleft trên map ──────
import json as _json

# ── KANJI ⇄ ROMAJI ALIAS TABLE ───────────────────────────────────────────────
# Cho phép search bằng kanji (vd "福島", "秋元") match với tên romaji trong entry
# (vd "Fukushima", "Akimoto"). Mỗi entry sẽ được gắn thêm "alias text" chứa tất
# cả romaji keyword tương ứng với kanji xuất hiện trong tên.
_KANJI_ALIAS = {
    # ── 47 tỉnh (Prefectures) ────────────────────────────────────────────────
    "北海道": "Hokkaido", "青森": "Aomori", "岩手": "Iwate", "宮城": "Miyagi",
    "秋田": "Akita", "山形": "Yamagata", "福島": "Fukushima", "茨城": "Ibaraki",
    "栃木": "Tochigi", "群馬": "Gunma", "埼玉": "Saitama", "千葉": "Chiba",
    "東京": "Tokyo", "神奈川": "Kanagawa", "新潟": "Niigata", "富山": "Toyama",
    "石川": "Ishikawa", "福井": "Fukui", "山梨": "Yamanashi", "長野": "Nagano",
    "岐阜": "Gifu", "静岡": "Shizuoka", "愛知": "Aichi", "三重": "Mie",
    "滋賀": "Shiga", "京都": "Kyoto", "大阪": "Osaka", "兵庫": "Hyogo",
    "奈良": "Nara", "和歌山": "Wakayama", "鳥取": "Tottori", "島根": "Shimane",
    "岡山": "Okayama", "広島": "Hiroshima", "山口": "Yamaguchi", "徳島": "Tokushima",
    "香川": "Kagawa", "愛媛": "Ehime", "高知": "Kochi", "福岡": "Fukuoka",
    "佐賀": "Saga", "長崎": "Nagasaki", "熊本": "Kumamoto", "大分": "Oita",
    "宮崎": "Miyazaki", "鹿児島": "Kagoshima", "沖縄": "Okinawa",
    # ── Landmark / địa danh kanji → romaji trong tên entry ───────────────────
    "馬の背": "Jogashima", "白浜": "Shirahama", "大波月": "Onjuku", "雀島": "Isumi",
    "真鶴": "Manazuru", "愛の鐘": "Cape Aiai", "千貫門": "Matsuzaki",
    "奥大井湖上": "Okuoikojo", "朝霧高原": "Asagiri Plateau", "御嶽山": "Ontake",
    "上高地": "Kamikochi", "燕山荘": "Enzan-so", "イルカ岩": "Enzan-so",
    "美ヶ原": "Utsukushihara", "渋峠": "Yugama Shibutoge", "上発知": "Sakura",
    "シダレザクラ": "Sakura", "湯ノ湖": "Oku-Nikko", "天地人橋": "Hoshinomura",
    "浄土平": "Azuma-kofuji", "御釜": "Okama Zao", "東滑川": "Higashinamekawa",
    "奥多摩湖": "Okutama", "犬吠埼": "Choshi Inubosaki", "九十九里浜": "Kujukuri Beach",
    "安房白浜": "Awa Shirahama", "神磯の鳥居": "Oarai Isosaki", "袋田の滝": "Fukuroda Falls",
    "プラトーさとみ": "Plateau Satomi", "尾瀬ヶ原": "Oze Numata", "玉原高原": "Tanbara Highlands",
    "三十槌氷柱": "Chichibu Misotsuchi", "中津峡": "Nakatsu Gorge", "前浜海岸": "Kozushima Maehama",
    "御蔵島": "Mikurajima Observatory", "南原千畳岩": "Hachijojima Nambara",
    "山中湖": "Yamanakako Panorama", "清泉寮": "Kiyosato Seisenryo", "新道峠": "Shindo Pass",
    "野辺山": "Nobeyama Radio Observatory", "高ボッチ高原": "Takabocchi Highlands",
    "曽爾高原": "Soni Highlands", "乗鞍畳平": "Norikura Tatamidaira", "平湯峠": "Hirayu Pass",
    "新穂高": "Shinhotaka Ropeway", "白川郷": "Shirakawago", "千里浜": "Chirihama Beach",
    "三方五湖": "Mikatagoko Rainbow Line", "鬼ヶ城": "Kumano Oni-ga-jo", "大王崎": "Daiozaki Lighthouse",
    "大台ヶ原": "Odaigahara Driveway", "天川村": "Tenkawa Miroku Pass", "西はりま天文台": "Nishiharima Observatory",
    "美星天文台": "Bisei Observatory", "蒜山高原": "Hiruzen Highlands", "鳥取砂丘": "Tottori Sand Dunes",
    "三朝温泉": "Misasa Onsen", "秋吉台": "Akiyoshidai Karst", "四国カルスト": "Shikoku Karst",
    "足摺岬": "Ashizuri Cape", "佐多岬": "Sata Cape", "草千里ヶ浜": "Aso Kusasenri",
    "大観峰": "Daikanbo", "生月島": "Ikitsuki Island", "波戸岬": "Yobuko Cape Hado",
    "高千穂": "Amaterasu Railway", "都井岬": "Cape Toi", "開聞岳": "Kaimondake",
    "百合ヶ浜": "Yoron Island", "平久保崎": "Ishigaki Hirakubozaki", "玉取崎": "Tamatorizaki Observatory",
    "星砂の浜": "Iriomote Hoshizuna Beach", "波照間島": "Hateruma Observatory", "残波岬": "Cape Zanpa",
    "古宇利大橋": "Kouri Bridge", "辺戸岬": "Cape Hedo", "東平安名崎": "Miyakojima Higashi-Hennazaki",
    "来間大橋": "Kurima Bridge", "青ヶ島": "Aogashima Observatory", "羽伏浦海岸": "Niijima Habushiura",
    "泊海岸": "Shikinejima Tomari Beach", "小笠原": "Ogasawara Weather Station",
    "霧ヶ峰": "Kirigamine Highlands", "白駒池": "Shirakoma Pond", "八千穂高原": "Yachiho Plateau",
    "千畳敷カール": "Senjojiki Cirque", "八方池": "Happo Pond", "栂池自然園": "Tsugaike Nature Park",
    "白馬岩岳": "Hakuba Iwatake", "志賀高原": "Shiga Highlands", "妙高高原": "Mt. Myoko",
    "弥彦山": "Yahiko Skyline", "瀬波海岸": "Senami Coast", "月山八合目": "Gassan Hachigome",
    "鳥海山": "Toriumi Observatory", "龍飛崎": "Cape Tappi", "能取岬": "Cape Notoro",
    "摩周湖": "Lake Mashu", "美幌峠": "Bihoro Pass", "屈斜路湖": "Lake Kussharo",
    "霧多布岬": "Cape Kiritappu", "襟裳岬": "Cape Erimo", "野付半島": "Notsuke Peninsula",
    "サロマ湖": "Lake Saroma", "知床峠": "Shiretoko Pass", "神威岬": "Cape Kamui",
    "大間崎": "Omazaki", "仏ヶ浦": "Hotokegaura", "十和田湖": "Lake Towada",
    "八甲田山": "Hakkoda", "乳頭温泉郷": "Nyuto Onsen", "田沢湖": "Tazawako",
    "入道崎": "Oga Nyudozaki", "浄土ヶ浜": "Jodogahama", "北山崎": "Kitayamazaki",
    "龍泉洞": "Ryusendo", "鳴子峡": "Naruko Gorge", "伊豆沼": "Izunuma",
    "羽黒山": "Mt. Haguro", "蔵王御釜": "Zao Okama", "只見線第一橋梁": "Tadami Bridge",
    "五色沼": "Goshikinuma", "猪苗代湖": "Inawashiro Lake", "雨晴海岸": "Amaharashi Coast",
    "室堂": "Tateyama Murodo", "庄川峡": "Shogawa Gorge", "見附島": "Mitsukejima",
    "白米千枚田": "Senmaida", "禄剛崎": "Rokkozaki", "白川八幡神社": "Shirakawa Hachiman",
    "恵那峡大橋": "Ena Ravine Bridge", "大望峠": "Daibo Pass", "乗鞍高原": "Norikura Kogen",
    "白馬大池": "Shirouma Oike", "野島崎": "Nojimazaki", "小弁天島": "Kobentenjima",
    "日御碕": "Izumo Hinomisaki", "宍道湖": "Lake Shinji", "橋杭岩": "Hashiguiiwa",
    "竹田城跡": "Takeda Castle", "伊根の舟屋": "Ine Funaya", "柏島": "Kashiwajima",
    "角島大橋": "Tsunoshima Bridge", "元乃隅神社": "Motonosumi Shrine", "父母ヶ浜": "Chichibugahama",
    "室戸岬": "Cape Muroto", "大内宿": "Ouchi-juku", "星峠の棚田": "Hoshitoge Rice Terraces",
    "桧原湖": "Lake Hibara", "尻屋崎": "Cape Shiriya", "小川原湖": "Lake Ogawara",
    "納沙布岬": "Cape Nosappu", "地球岬": "Cape Chikyu", "オンネトー": "Lake Onneto",
    "青い池": "Shirogane Blue Pond", "恵山岬": "Cape Esan", "黄金崎": "Koganezaki",
    "五箇山相倉集落": "Gokayama Ainokura", "三国峠": "Mikuni Pass", "奥入瀬渓流": "Oirase Stream",
    "種差海岸": "Tanesashi Coast", "蕪島神社": "Kabushima Shrine", "厳美渓": "Genbikei Gorge",
    "栗駒山": "Mt. Kurikoma", "秋元湖": "Lake Akimoto", "秋元": "Akimoto",
    "磐梯山": "Bandai-san", "磐梯": "Bandai",
    # ── Locations 101-250 (added in v5.80+) ────────────────────────────────
    # Hokkaido
    "能取": "Cape Notoro", "知床": "Shiretoko Pass", "野付": "Notsuke Peninsula",
    "サロマ": "Lake Saroma", "釧路湿原": "Akan Crane", "阿寒湖": "Lake Akan",
    "落石岬": "Cape Ochiishi", "洞爺湖": "Lake Toya", "登別地獄谷": "Noboribetsu Jigokudani",
    "青い池": "Shirogane Blue Pond", "三国峠": "Mikuni Pass",
    # Tohoku (101-174)
    "船形山": "Funagata-yama",
    # Ishikawa / Toyama / Fukui
    "白山": "Hakusan Chokaisanso", "雨晴": "Amaharashi Coast",
    "見附島": "Mitsukejima", "千枚田": "Senmaida", "禄剛": "Rokkozaki",
    "庄川峡": "Shogawa Gorge", "五箇山": "Gokayama Ainokura",
    "東尋坊": "Tojinbo", "永平寺": "Eiheiji Temple",
    # Nagano (additional)
    "大望峠": "Daibo Pass", "乗鞍高原": "Norikura Kogen", "白馬大池": "Shirouma Oike",
    "野島崎": "Nojimazaki",
    # Shimane / Tottori / Okayama / Hiroshima
    "日御碕": "Izumo Hinomisaki", "仁摩": "Nima Sand Museum",
    "出雲大社": "Izumo Taisha", "足立美術館": "Adachi Museum", "隠岐": "Oki Islands",
    "大山": "Tottori Daisen", "蒜山": "Hiruzen Highlands",
    "鞆の浦": "Tomonoura", "三段峡": "Sandankyo Gorge", "大久野島": "Okunoshima",
    "三谷峡": "Mitani Valley",
    # Wakayama / Mie / Nara
    "潮岬": "Shionomisaki Cape", "那智の滝": "Nachi Falls",
    "三段壁": "Sandanbeki", "高野山": "Mt. Koya",
    "伊勢神宮": "Ise Jingu",
    # Kyoto / Hyogo
    "成相寺": "Nariai-ji Temple", "天橋立": "Amanohashidate",
    "久美浜": "Kumihama Bay", "城崎": "Kinosaki Onsen",
    "姫路城": "Himeji Castle", "明石海峡大橋": "Akashi Kaikyo Bridge",
    # Shiga / Gifu
    "琵琶湖": "Lake Biwa Terrace", "彦根城": "Hikone Castle",
    "郡上八幡": "Gujo Hachiman", "馬籠宿": "Magome-juku",
    # Kagawa / Tokushima / Ehime / Kochi
    "父母ヶ浜": "Chichibugahama", "金刀比羅宮": "Kotohira-gu",
    "大歩危峡": "Oboke Gorge", "祖谷": "Iya Valley",
    "石鎚山": "Mt. Ishizuchi", "道後温泉": "Dogo Onsen", "佐田岬": "Sadamisaki Peninsula",
    "室戸ジオパーク": "Muroto Geopark", "桂浜": "Katsurahama Beach",
    "足摺": "Ashizuri Cape", "四万十": "Shimanto River",
    # Yamaguchi / Kyushu
    "角島大橋": "Tsunoshima Bridge", "元乃隅": "Motonosumi Shrine",
    "秋吉台": "Akiyoshidai Karst", "錦帯橋": "Kintaikyo Bridge",
    "太宰府": "Dazaifu Tenmangu", "唐津城": "Karatsu Castle",
    "吉野ヶ里": "Yoshinogari", "グラバー園": "Nagasaki Glover",
    "久住高原": "Kuju Highlands",
    "熊本城": "Kumamoto Castle", "臼杵石仏": "Usuki Stone Buddhas",
    "別府地獄": "Beppu Hells", "高千穂峡": "Takachiho Gorge",
    "都井岬": "Cape Toi", "桜島溶岩": "Sakurajima",
    "霧島神宮": "Kirishima Shrine", "屋久島": "Yakushima",
    "奄美大島": "Amami Oshima",
    # Okinawa
    "首里城": "Shuri Castle", "斎場御嶽": "Sefa-utaki",
    "万座毛": "Cape Manzamo", "中城城": "Nakagusuku Castle",
    "勝連城": "Katsuren Castle", "座喜味城": "Zakimi Castle",
    "真栄田岬": "Cape Maeda", "慶良間": "Kerama Islands",
    "ジャングル": "Iriomote Jungle",

    # ── Alternate / common place names (tên gọi phổ biến khác của địa danh) ──
    "城ヶ島": "Jogashima", "伊豆大島": "Izu Oshima", "三浦半島": "Manazuru",
    "富士山": "Fuji", "富士五湖": "Fuji Five Lakes", "河口湖": "Kawaguchiko",
    "野尻湖": "Nojiriko", "美ヶ原高原": "Utsukushihara", "霧ヶ峰高原": "Kirigamine Highlands",
    "白馬村": "Hakuba", "蓼科": "Tateshina", "車山": "Kurumayama",
    "陽明門": "Oku-Nikko", "中禅寺湖": "Oku-Nikko", "華厳の滝": "Oku-Nikko",
    "知床": "Shiretoko Pass", "摩周": "Lake Mashu", "屈斜路": "Lake Kussharo",
    "阿蘇": "Aso Kusasenri", "霧島": "Kaimondake", "桜島": "Kagoshima",
    "石垣島": "Ishigaki Hirakubozaki", "宮古島": "Miyakojima Higashi-Hennazaki",
    "石垣": "Ishigaki Hirakubozaki", "宮古": "Miyakojima Higashi-Hennazaki",
    "西表島": "Iriomote Hoshizuna Beach", "波照間": "Hateruma Observatory",
    "与論島": "Yoron Island", "屋久島": "Kagoshima", "種子島": "Kagoshima",
    "礪波": "Shogawa Gorge", "五箇山": "Gokayama Ainokura", "白川村": "Shirakawago",
    "恵那峡": "Ena Ravine Bridge", "高山": "Hirayu Pass", "奥飛騨": "Hirayu Pass",
    "天橋立": "Ine Funaya", "丹後": "Ine Funaya", "下田": "Shimoda",
    "南伊豆": "Cape Aiai", "石廊崎": "Cape Aiai", "西伊豆": "Koganezaki",
    "鳥羽": "Daiozaki Lighthouse", "志摩": "Daiozaki Lighthouse",
    "天草": "Amaterasu Railway", "由布岳": "Hiruzen Highlands",
    # ── Locations 251-266 ────────────────────────────────────────────────────
    "いすみ鉄道": "Isumi Railway Crossing", "第二五之町踏切": "Isumi Railway Crossing",
    "大山千枚田": "Oyama Senmaida", "東浪見の鳥居": "Tonami no Torii",
    "あさひ舟川": "Asahi Funakawa", "春の四重奏": "Asahi Funakawa",
    "真脇遺跡": "Mawaki Ruins", "星の観察館": "Hoshi no Kanrankan",
    "白山展望台": "Hakusan Tenbodai",
    "鹿角平": "Shikanotsuno Observatory", "郡山布引": "Koriyama Nunobiki Wind Farm",
    "磐梯山眺望": "Bandaisan Viewpoint", "かねやまふれあい": "Kaneyama Fureai Hiroba",
    "上野スカイブリッジ": "Ueno Sky Bridge", "くらぶちこども天文台": "Kurabuchi Children Observatory",
    "神津牧場天文台": "Kozumaki Ranch Observatory", "高根展望台": "Takane Observatory",
    "奥只見ダム": "Okutadami Dam",
}

_loc_js_list = _json.dumps([
    {"name": name, "lat": coords[0], "lon": coords[1], "area": LOCATION_AREA.get(name, "")}
    for name, coords in LOCATION_DATABASE.items()
])
_kanji_alias_js = _json.dumps(_KANJI_ALIAS, ensure_ascii=False)

_SEARCH_CTRL_TEMPLATE = Template("""
{% macro script(this, kwargs) %}
(function(){
  var _DB = {{ this.loc_list }};
  var _ALIAS = {{ this.alias_dict }};
  var _RG = {{ this.region_json }};

  var SearchCtrl = L.Control.extend({
    options: { position: 'topleft' },
    onAdd: function(map) {
      var wrapper = L.DomUtil.create('div', '');
      wrapper.style.cssText = 'position:relative;';
      L.DomEvent.disableClickPropagation(wrapper);
      L.DomEvent.disableScrollPropagation(wrapper);

      // ── Container row ──────────────────────────────────────────────────────
      var row = L.DomUtil.create('div', 'astro-search-row', wrapper);
      row.style.cssText = (
        'display:flex;align-items:center;gap:5px;'
        + 'background:rgba(15,23,42,0.07);border:1px solid rgba(255,255,255,0.14);border-top:none;border-left:none;'
        + '-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);'
        + 'border-radius:0 0 14px 0;padding:4px 9px 4px 4px;box-shadow:0 4px 16px rgba(0,0,0,0.45), inset 0 -1px 0 rgba(255,255,255,0.10);'
      );

      // ── Nút ☰ bật/tắt menu vùng miền (mặc định ẩn) ───────────────────────────
      var tog = L.DomUtil.create('button', 'astro-menu-btn', row);
      tog.type = 'button'; tog.title = 'Regions and locations';
      tog.setAttribute('aria-label', 'Show or hide the regions and locations menu'); tog.setAttribute('aria-expanded', 'false');
      tog.style.cssText = 'display:flex;align-items:center;justify-content:center;width:26px;height:24px;padding:0;margin:0 2px 0 0;border:0;border-radius:8px;cursor:pointer;flex-shrink:0;background:transparent;';
      tog.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#fbbf24" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';

      // ── Search icon ────────────────────────────────────────────────────────
      var icon = L.DomUtil.create('span', '', row);
      icon.innerHTML = '&#128269;';
      icon.style.cssText = 'font-size:14px;cursor:pointer;color:#94a3b8;line-height:1;flex-shrink:0;';

      // ── Input ──────────────────────────────────────────────────────────────
      var inp = L.DomUtil.create('input', '', row);
      inp.type = 'text'; inp.setAttribute('autocomplete','off'); inp.setAttribute('autocorrect','off'); inp.setAttribute('autocapitalize','off'); inp.spellcheck = false; inp.name = 'astro-loc-q-' + Math.random().toString(36).slice(2,7);
      inp.placeholder = 'Search location…';
      inp.style.cssText = (
        'background:transparent;border:none;outline:none;'
        + 'color:#e2e8f0;font-size:12px;width:105px;'
        + 'font-family:sans-serif;padding:0;'
      );

      // ── Clear button ───────────────────────────────────────────────────────
      var clr = L.DomUtil.create('span', '', row);
      clr.innerHTML = '&#10005;';
      clr.style.cssText = 'font-size:11px;cursor:pointer;color:#64748b;display:none;flex-shrink:0;';
      L.DomEvent.on(clr, 'click', function(){
        inp.value = '';
        clr.style.display = 'none';
        dropdown.style.display = 'none';
        inp.focus();
      });

      // ── Dropdown ───────────────────────────────────────────────────────────
      var dropdown = L.DomUtil.create('div', 'astro-search-list', wrapper);
      dropdown.style.cssText = (
        'position:absolute;top:40px;left:6px;z-index:9999;width:200px;max-width:calc(100vw - 24px);padding:5px 5px 1px;'
        + 'font-family:Inter,system-ui,-apple-system,sans-serif;background:rgba(15,23,42,0.03);border:1px solid rgba(255,255,255,0.09);'
        + 'border-radius:16px;-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px);'
        + 'box-shadow:0 10px 34px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.14);'
        + 'max-height:400px;overflow-y:auto;overscroll-behavior:contain;display:none;'
      );


      // ── Menu vùng miền → địa điểm (nút ☰ bật/tắt, mặc định ẩn) ───────────────────────
      var panel = L.DomUtil.create('div', 'astro-menu-panel', wrapper);
      panel.style.cssText = (
        'display:none;margin:6px 0 0 6px;width:200px;max-width:calc(100vw - 24px);overflow-y:auto;overscroll-behavior:contain;'
        + 'padding:5px 5px 1px;border-radius:14px;font-family:Inter,system-ui,-apple-system,sans-serif;'
        + 'background:rgba(15,23,42,0.03);border:1px solid rgba(255,255,255,0.09);'
        + '-webkit-backdrop-filter:blur(2px);backdrop-filter:blur(2px);'
        + 'box-shadow:0 10px 34px rgba(0,0,0,0.50), inset 0 1px 0 rgba(255,255,255,0.18);'
      );
      var _panelOpen = false, _openReg = {}, _groups = null;
      var _TINT = {
        clear:  'linear-gradient(135deg,rgba(49,46,129,.10),rgba(30,64,175,.05))',
        partly: 'linear-gradient(135deg,rgba(51,65,99,.09),rgba(71,85,105,.05))',
        cloudy: 'linear-gradient(135deg,rgba(71,85,105,.08),rgba(100,116,139,.05))',
        rain:   'linear-gradient(135deg,rgba(23,52,89,.12),rgba(37,99,135,.06))',
        snow:   'linear-gradient(135deg,rgba(56,86,120,.10),rgba(125,160,190,.05))',
        none:   'linear-gradient(135deg,rgba(30,41,59,.06),rgba(51,65,85,.04))'
      };
      function _sizePanel(){
        var h = map.getSize().y - row.offsetHeight - 22;
        panel.style.maxHeight = Math.max(140, h) + 'px';
        dropdown.style.maxHeight = Math.max(140, h) + 'px';
      }
      function _ico(c){
        var S = 'width="17" height="17" viewBox="0 0 24 24" fill="none" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"';
        var CL = 'M17.5 19H7a4 4 0 01-.6-7.96A5.5 5.5 0 0117 9.5a4.75 4.75 0 01.5 9.5z';
        var MO = 'M20 14.5A8 8 0 019.5 4 8 8 0 1020 14.5z';
        var moon = function(tf){ return '<path d="'+MO+'"'+(tf?' transform="'+tf+'"':'')+' stroke="#fde68a" fill="rgba(253,230,138,.28)"/>'; };
        var cloud = function(tf, st){ return '<path d="'+CL+'"'+(tf?' transform="'+tf+'"':'')+' stroke="'+(st||'#e2e8f0')+'" fill="rgba(226,232,240,.20)"/>'; };
        if (c === 'clear')  return '<svg '+S+'>'+moon('')+'</svg>';
        if (c === 'partly') return '<svg '+S+'>'+moon('translate(1,0) scale(.6)')+cloud('translate(5,5) scale(.75)')+'</svg>';
        if (c === 'cloudy') return '<svg '+S+'>'+cloud('')+'</svg>';
        if (c === 'rain')   return '<svg '+S+'>'+cloud('translate(0,-2.5)','#cbd5e1')+'<path d="M8 19.5l-.8 2.4M12 19.5l-.8 2.4M16 19.5l-.8 2.4" stroke="#60a5fa"/></svg>';
        if (c === 'snow')   return '<svg '+S+'>'+cloud('translate(0,-2.5)','#e0f2fe')+'<g fill="#bae6fd" stroke="none"><circle cx="8" cy="20.2" r="1"/><circle cx="12" cy="21.6" r="1"/><circle cx="16" cy="20.2" r="1"/></g></svg>';
        return '<svg '+S+'><path d="M8 12h8" stroke="#94a3b8"/></svg>';
      }
      function _cleanName(n){
        var a = n.replace(/^[0-9]+[.][ ]*/, '');
        var s = a.split('').filter(function(c){ return c.charCodeAt(0) < 128; }).join('').replace(/[ ]*,[ ]*[^,]*$/, '').replace(/[ ]+/g, ' ').trim();
        return s || a;
      }
      function _dispOf(it){ return it.disp || _cleanName(it.name); }
      function _prefOf(it){ var p = it.name.split(',').pop().trim(); return /^[ -~]+$/.test(p) ? p : ''; }
      function _wxOf(it){
        try { var w = window.parent.__astroWx; return w ? w[it.lat.toFixed(4) + ',' + it.lon.toFixed(4)] : null; } catch (e) { return null; }
      }
      function _selKey(){ try { return window.parent.__astroSel.k || ''; } catch (e) { return ''; } }
      function _group(){
        if (_groups) return _groups;
        var g = {};
        _RG.order.forEach(function(r){ g[r] = []; });
        _DB.forEach(function(it){
          var p = it.name.split(',').pop().trim(), r = _RG.map[p];
          if (r && g[r]) g[r].push({it: it, name: _dispOf(it), pref: p});
        });
        Object.keys(g).forEach(function(r){
          var ord = [], seen = {};
          g[r].forEach(function(e){ if (!(e.pref in seen)) { seen[e.pref] = ord.length; ord.push(e.pref); } });
          g[r] = g[r].map(function(e, i){ return [seen[e.pref], i, e]; }).sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; }).map(function(t){ return t[2]; });
        });
        _groups = g; return g;
      }
      function _mkRow(e){
        var w = _wxOf(e.it), cond = w ? w[2] : 'none';
        var sel = (e.it.lat.toFixed(4) + ',' + e.it.lon.toFixed(4)) === _selKey();
        var b = document.createElement('button'); b.type = 'button'; b._bg = (_TINT[cond] || _TINT.none);
        b.style.cssText = (
          'display:flex;align-items:center;justify-content:space-between;gap:5px;width:100%;margin:0 0 2px;padding:2px 7px;'
          + 'text-align:left;cursor:pointer;border-radius:9px;color:#f8fafc;font:inherit;'
          + 'background:' + (_TINT[cond] || _TINT.none) + ';border:1.5px solid ' + (sel ? '#fbbf24' : 'rgba(255,255,255,0.07)') + ';'
          + 'box-shadow:inset 0 1px 0 rgba(255,255,255,0.10);'
        );
        var l = document.createElement('span'); l.style.cssText = 'display:flex;flex-direction:column;gap:0;min-width:0;';
        var n = document.createElement('span'); n.textContent = e.name;
        n.style.cssText = 'font-size:10.5px;line-height:1.15;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;';
        b.title = e.pref + (w ? ' · now ' + w[0] + '° · tonight cloud ' + w[1] + '%' : '');
        l.appendChild(n);
        if (e.pref) { var s2 = document.createElement('span'); s2.textContent = e.pref; s2.style.cssText = 'font-size:8.5px;line-height:1.1;color:#b6c2d4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'; l.appendChild(s2); }
        var r = document.createElement('span'); r.style.cssText = 'display:flex;align-items:center;gap:6px;flex-shrink:0;';
        var ic = document.createElement('span'); ic.style.cssText = 'display:flex;'; ic.innerHTML = _ico(cond);
        r.appendChild(ic);
        if (w) { var t = document.createElement('span'); t.textContent = w[0] + '°'; t.style.cssText = 'font-size:12px;font-weight:300;min-width:22px;text-align:right;'; r.appendChild(t); }
        b.appendChild(l); b.appendChild(r);
        L.DomEvent.on(b, 'click', function(){ _selectItem(e.it); });
        return b;
      }
      function _regCond(list){
        var n = 0, cl = 0, rn = 0, sn = 0;
        list.forEach(function(e){ var w = _wxOf(e.it); if (!w) return; n++; cl += w[1]; if (w[2] === 'rain') rn++; if (w[2] === 'snow') sn++; });
        if (!n) return 'none';
        if (sn / n >= 0.3) return 'snow';
        if (rn / n >= 0.3) return 'rain';
        cl /= n; return cl <= 25 ? 'clear' : cl <= 65 ? 'partly' : 'cloudy';
      }
      function _buildPanel(){
        panel.innerHTML = '';
        var g = _group();
        _RG.order.forEach(function(rk){
          var list = g[rk]; if (!list || !list.length) return;
          var open = !!_openReg[rk];
          var h = document.createElement('button'); h.type = 'button';
          h.setAttribute('aria-expanded', open ? 'true' : 'false');
          h.style.cssText = ('display:flex;align-items:center;gap:8px;width:100%;margin:0 0 2px;padding:3px 8px;text-align:left;cursor:pointer;'
            + 'border-radius:11px;color:#f8fafc;font:inherit;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);'
            + 'box-shadow:inset 0 1px 0 rgba(255,255,255,0.14);');
          h.innerHTML = '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#e2e8f0" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0">'
            + (open ? '<path d="M6 9l6 6 6-6"/>' : '<path d="M9 6l6 6-6 6"/>') + '</svg>';
          var nm = document.createElement('span'); nm.textContent = _RG.labels[rk] || rk; nm.style.cssText = 'flex:1;font-size:11.5px;font-weight:700;';
          var rc = _regCond(list); var ri = document.createElement('span'); ri.style.cssText = 'display:flex;'; ri.innerHTML = _ico(rc);
          var ct = document.createElement('span'); ct.textContent = list.length;
          ct.style.cssText = 'font-size:9.5px;font-weight:700;color:#fcd34d;background:rgba(251,191,36,0.16);border-radius:999px;padding:0 6px;';
          h.appendChild(nm); h.appendChild(ri); h.appendChild(ct);
          L.DomEvent.on(h, 'click', function(ev){ L.DomEvent.stop(ev); _openReg[rk] = !_openReg[rk]; var st0 = panel.scrollTop; setTimeout(function(){ _buildPanel(); panel.scrollTop = st0; }, 0); });
          panel.appendChild(h);
          if (open) {
            var box = document.createElement('div'); box.style.cssText = 'padding-left:3px;';
            list.forEach(function(e){ box.appendChild(_mkRow(e)); });
            panel.appendChild(box);
          }
        });
      }
      function _setPanel(on){
        _panelOpen = on;
        panel.style.display = on ? 'block' : 'none';
        tog.setAttribute('aria-expanded', on ? 'true' : 'false');
        tog.style.background = on ? 'rgba(251,191,36,0.22)' : 'transparent';
        if (on) { dropdown.style.display = 'none'; _sizePanel(); _buildPanel(); }
        try { window.parent.document.body.classList.toggle('astro-menu-open', on); } catch (e) {}
        _vis();
      }
      function _vis(){
        var show = _panelOpen || document.activeElement === inp || !!inp.value;
        inp.style.display = show ? '' : 'none';
        if (!show) clr.style.display = 'none';
        _fitW();
      }
      // Điện thoại: ô search chỉ rộng vừa chữ "Search location…"; menu & danh sách kết quả rộng bằng đúng ô search
      function _fitW(){
        try {
          if (map.getSize().x > 600) {
            inp.style.width = ''; inp.style.flex = '';
            panel.style.width = ''; panel.style.minWidth = ''; panel.style.marginLeft = '';
            dropdown.style.width = ''; dropdown.style.left = ''; return;
          }
          var sp = document.createElement('span');
          sp.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font:' + getComputedStyle(inp).font;
          sp.textContent = inp.placeholder; document.body.appendChild(sp);
          var tw = sp.getBoundingClientRect().width; document.body.removeChild(sp);
          inp.style.flex = 'none'; inp.style.width = (Math.ceil(tw) + 3) + 'px';
          // menu & kết quả rộng đúng bằng ô search: panel width:0 + min-width:100% (không làm rộng khung bọc), dropdown absolute 100%
          panel.style.boxSizing = dropdown.style.boxSizing = 'border-box';
          panel.style.width = '0'; panel.style.minWidth = '100%'; panel.style.marginLeft = '0';
          dropdown.style.width = '100%'; dropdown.style.left = '0';
        } catch (e) {}
      }
      function _closePanel(){ if (_panelOpen) _setPanel(false); }
      L.DomEvent.on(tog, 'click', function(){ _setPanel(!_panelOpen); });
      L.DomEvent.on(icon, 'click', function(){ if (!_panelOpen) _setPanel(true); });
      // Điện thoại: đang gõ search thì ẩn khung PERFECT NIGHT (khung này che mất chữ trong ô search)
      function _typing(on){ try { window.parent.document.body.classList.toggle('astro-typing', !!on && map.getSize().x <= 600); } catch (e) {} }
      L.DomEvent.on(inp, 'blur', function(){ _typing(false); setTimeout(_vis, 150); });
      L.DomEvent.on(inp, 'focus', function(){ _typing(true); _vis(); });
      L.DomEvent.on(inp, 'input', _vis);
      _vis();
      try { window.parent.document.body.classList.remove('astro-menu-open'); } catch (e) {} try { window.parent.document.body.classList.remove('astro-typing'); } catch (e) {}
      map.whenReady(function(){ setTimeout(function(){ try {
        var _P0 = window.parent, _first = !_P0.__astroMenuInit; _P0.__astroMenuInit = true;
        if (_first) _setPanel(true);
      } catch (e) {} }, 700); });
      L.DomEvent.disableClickPropagation(panel); L.DomEvent.disableScrollPropagation(panel);
      map.on('resize', function(){ if (_panelOpen) _sizePanel(); _fitW(); });
      document.addEventListener('keydown', function(ev){ if (ev.key === 'Escape') _closePanel(); });
      try { window.parent.addEventListener('astro-wx', function(){ if (_panelOpen) { var s0 = panel.scrollTop; _buildPanel(); panel.scrollTop = s0; } }); } catch (e) {}

      var _activeIdx = -1;
      var _items = [];

      function _highlight(idx) {
        _items.forEach(function(el, i){
          el.style.background = (i === idx) ? 'rgba(59,130,246,0.35)' : (el._bg || '');
        });
        _activeIdx = idx;
      }

      function _selectItem(item) {
        _closePanel();
        inp.value = '';
        dropdown.style.display = 'none';
        clr.style.display = 'none';
        var _z = item.z || 8;
        map.setView([item.lat, item.lon], _z, {animate:true, duration:0.8});
        // Fly Windy to same location
        if (typeof window.flyWindy === 'function') {
          window.flyWindy(item.lat, item.lon, _z);
        }
        // Fire synthetic click so Python receives last_clicked and updates session state.
        // Delay 900ms to let map animation finish first.
        setTimeout(function(){
          map.fire('click', { latlng: L.latLng(item.lat, item.lon) });
        }, 900);
      }

      function _buildDropdown(results, isTopList) {
        isTopList = !!isTopList;
        dropdown.innerHTML = '';
        _items = [];
        _activeIdx = -1;
        if (results.length === 0) {
          // Nếu query là region command (có trailing space chờ số) → ẩn dropdown
          // để không rơi vào geocodeAndFly khi Enter
          var _qNow = inp.value.trim().toLowerCase().replace(/\s+/g,' ');
          var _RNchk = ['hokkaido','tohoku','kanto','chubu','kansai','chugoku','shikoku','kyushu','okinawa','japan'];
          var _isRegionCmd = _RNchk.some(function(r){
            return _qNow === r || new RegExp('^'+r+' [1-6]$').test(_qNow)
              || new RegExp('^'+r+' *$').test(_qNow);
          }) || /^mkw(\s+(best|[1-6]))?$/.test(_qNow);
          if (_isRegionCmd) { dropdown.style.display = 'none'; return; }
          var empty = L.DomUtil.create('div', '', dropdown);
          empty.style.cssText = 'padding:10px 14px;color:#64748b;font-size:12px;';
          empty.textContent = 'No match — press Enter to geocode';
          dropdown.style.display = 'block';
          return;
        }
        // Header label
        var hdr = L.DomUtil.create('div', '', dropdown);
        hdr.style.cssText = 'padding:2px 6px 4px;font-size:9.5px;color:#cbd5e1;opacity:.7;'
          + 'font-weight:700;letter-spacing:0.05em;text-transform:uppercase;';
        hdr.textContent = isTopList ? 'All locations (' + _DB.length + ')' : 'Results';
        results.slice(0, isTopList ? _DB.length : 30).forEach(function(item, i) {
          var el = _mkRow({it: item, name: _dispOf(item), pref: _prefOf(item)});
          dropdown.appendChild(el);
          _items.push(el);
          L.DomEvent.on(el, 'mouseover', function(){ _highlight(i); });
        });
        dropdown.style.display = 'block';
      }

      // ── Geocode fallback via Nominatim ─────────────────────────────────────
      function _geocodeAndFly(query) {
        var url = 'https://nominatim.openstreetmap.org/search?format=json&q='
          + encodeURIComponent(query) + '&limit=1';
        fetch(url, { headers: { 'User-Agent': 'AstroMapPro/7.0' }})
          .then(function(r){ return r.json(); })
          .then(function(data){
            if (data && data.length > 0) {
              var lat = parseFloat(data[0].lat);
              var lon = parseFloat(data[0].lon);
              map.setView([lat, lon], 8, {animate:true, duration:0.8});
              // Fly Windy to geocoded location
              if (typeof window.flyWindy === 'function') {
                window.flyWindy(lat, lon, 8);
              }
              dropdown.innerHTML = '';
              var found = L.DomUtil.create('div', '', dropdown);
              found.style.cssText = 'padding:8px 14px;font-size:12px;color:#34d399;';
              found.textContent = data[0].display_name;
              found.innerHTML = '&#128205; ' + data[0].display_name;
              dropdown.style.display = 'block';
              setTimeout(function(){
                map.fire('click', { latlng: L.latLng(lat, lon) });
              }, 900);
            } else {
              dropdown.innerHTML = '';
              var nf = L.DomUtil.create('div', '', dropdown);
              nf.style.cssText = 'padding:8px 14px;font-size:12px;color:#f87171;';
              nf.textContent = 'Location not found';
              dropdown.style.display = 'block';
            }
          })
          .catch(function(){
            dropdown.innerHTML = '';
            var err = L.DomUtil.create('div', '', dropdown);
            err.style.cssText = 'padding:8px 14px;font-size:12px;color:#f87171;';
            err.textContent = 'Geocoding error';
            dropdown.style.display = 'block';
          });
      }

      // ── Địa điểm ngoài database (quận/huyện/thành phố/địa danh): gợi ý trực tiếp qua geocoding, chọn → ghim đúng chỗ đó ──
      var _GEO_CC = 'JP', _GEO_LANG = 'en', _geoTok = 0, _geoTimer = null;
      function _geoRows(list, q, tok){
        if (tok !== _geoTok || inp.value.trim().toLowerCase().replace(/\s+/g,' ') !== q) return;
        list = list.filter(function(p){
          return !_DB.some(function(d){ return Math.abs(d.lat - p.lat) < 0.03 && Math.abs(d.lon - p.lon) < 0.03; });
        }).slice(0, 5);
        if (!list.length) return;
        if (!_items.length) { dropdown.innerHTML = ''; }
        var h = L.DomUtil.create('div', '', dropdown);
        h.style.cssText = 'padding:6px 6px 4px;font-size:9.5px;color:#cbd5e1;opacity:.7;font-weight:700;letter-spacing:0.05em;text-transform:uppercase;';
        h.textContent = 'Places';
        list.forEach(function(p){
          var el = _mkRow({it: {name: p.name, lat: p.lat, lon: p.lon, z: 10, place: true}, name: p.name, pref: p.pref});
          dropdown.appendChild(el);
          var i = _items.length; _items.push(el);
          L.DomEvent.on(el, 'mouseover', function(){ _highlight(i); });
        });
        dropdown.style.display = 'block';
      }
      function _placesSearch(q){
        if (_geoTimer) clearTimeout(_geoTimer);
        if (q.length < 2) return;
        var tok = ++_geoTok;
        _geoTimer = setTimeout(function(){
          var u = 'https://geocoding-api.open-meteo.com/v1/search?count=8&format=json&language=' + _GEO_LANG
            + '&countryCode=' + _GEO_CC + '&name=' + encodeURIComponent(q);
          fetch(u).then(function(r){ return r.json(); }).then(function(d){
            var L1 = (d && d.results || []).map(function(r){
              return {name: r.name, pref: [r.admin2, r.admin1].filter(function(x, i, a){ return x && a.indexOf(x) === i; }).join(', '), lat: r.latitude, lon: r.longitude};
            });
            if (L1.length) return _geoRows(L1, q, tok);
            var n = 'https://nominatim.openstreetmap.org/search?format=json&limit=5&addressdetails=1&accept-language=' + _GEO_LANG
              + '&countrycodes=' + _GEO_CC.toLowerCase() + '&q=' + encodeURIComponent(q);
            return fetch(n).then(function(r){ return r.json(); }).then(function(a){
              _geoRows((a || []).map(function(r){
                var ad = r.address || {};
                return {name: (r.name || (r.display_name || '').split(',')[0]),
                        pref: [ad.city || ad.town || ad.county || '', ad.state || ad.province || ''].filter(Boolean).join(', '),
                        lat: parseFloat(r.lat), lon: parseFloat(r.lon)};
              }), q, tok);
            });
          }).catch(function(){});
        }, 350);
      }

      // ── Input events ───────────────────────────────────────────────────────
      // Show all locations on focus (when input is empty)
      // (menu vùng miền mở bằng nút ☰; focus ô Search không còn xổ cả danh sách)

      L.DomEvent.on(inp, 'blur', function(){
        // Slight delay so click on dropdown item fires first
        setTimeout(function(){
          if (inp.value.trim() === '') {
            dropdown.style.display = 'none';
          }
        }, 200);
      });

      L.DomEvent.on(inp, 'input', function(){
        var qRaw = inp.value.trim();
        if (qRaw) { _closePanel(); _sizePanel(); }
        var q = qRaw.toLowerCase().replace(/\u00A0/g, ' ').replace(/\s+/g, ' ');
        clr.style.display = q ? 'inline' : 'none';
        if (!q) { dropdown.style.display = 'none'; return; }
        var _REGION_LABEL = { hokkaido:'Hokkaido', tohoku:'Tohoku', kanto:'Kanto', chubu:'Chubu',
          kansai:'Kansai', chugoku:'Chugoku', shikoku:'Shikoku', kyushu:'Kyushu', okinawa:'Okinawa', japan:'All Japan' };
        // ── "help" — hiển thị danh sách keyword, không thực hiện lệnh gì ──────
        if (/^help$/.test(q)) {
          dropdown.innerHTML = '';
          _items = []; _activeIdx = -1;
          var helpLines = [
            {label: 'Search area keyword:', desc: 'hokkaido / tohoku / kanto / chubu / kansai / chugoku / shikoku / kyushu / okinawa / japan', color: '#94a3b8'},
            {label: 'Search best location keyword:', desc: 'best', color: '#34d399'},
            {label: 'Search tonight keyword:', desc: 'tonight', color: '#fbcfe8'},
            {label: 'Turn off search results:', desc: 'off', color: '#94a3b8'},
          ];
          helpLines.forEach(function(h) {
            var row = L.DomUtil.create('div', '', dropdown);
            row.style.cssText = 'padding:7px 14px;font-size:12px;'
              + 'color:#cbd5e1;border-bottom:1px solid rgba(51,65,85,0.4);'
              + 'cursor:default;';
            var lbl = L.DomUtil.create('div', '', row);
            lbl.textContent = h.label; lbl.style.cssText = 'font-weight:700;color:' + h.color + ';margin-bottom:2px;';
            var desc = L.DomUtil.create('div', '', row);
            desc.textContent = h.desc; desc.style.cssText = 'font-size:11px;opacity:0.85;color:' + h.color + ';';
          });
          dropdown.style.display = 'block';
          return;
        }
        // ── "off" — tắt kết quả search ngay, không load data ──────────────────
        if (/^off$/.test(q)) {
          dropdown.innerHTML = '';
          _items = []; _activeIdx = -1;
          var row = L.DomUtil.create('div', '', dropdown);
          row.style.cssText = 'padding:7px 14px;cursor:pointer;font-size:12px;'
            + 'color:#94a3b8;display:flex;justify-content:space-between;align-items:center;';
          var lbl = L.DomUtil.create('span', '', row);
          lbl.textContent = 'off'; lbl.style.fontWeight = '700';
          var desc = L.DomUtil.create('span', '', row);
          desc.textContent = 'Turn off search results'; desc.style.cssText = 'font-size:10px;opacity:0.65;';
          L.DomEvent.on(row, 'click', function(){
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerOff === 'function') window._triggerOff();
          });
          dropdown.style.display = 'block';
          return;
        }
        // Hidden keyword — "<region>" / "<region> N" / "best <region>" / "tonight <region>"
        // NOTE: q is already normalized (single space between words) by the input handler above,
        // so we use a literal space character here instead of \s+ to avoid any risk of backslash
        // characters being altered across Python/Jinja2/iframe-srcdoc serialization layers.
        var _REGION_NAMES = ['hokkaido','tohoku','kanto','chubu','kansai','chugoku','shikoku','kyushu','okinawa','japan'];
        var _regionPattern = '(' + _REGION_NAMES.join('|') + ')';
        var _bareRegionRe  = new RegExp('^' + _regionPattern + '( [1-6])?$');
        var _bareTypingRe  = new RegExp('^' + _regionPattern + ' *$');
        var _regionBestRe  = new RegExp('^' + _regionPattern + ' best$');
        var _bestRegionRe   = new RegExp('^best( ' + _regionPattern + ')?$');
        var _tonightRegionRe= new RegExp('^tonight( ' + _regionPattern + ')?$');
        var _qIsBest    = (q === 'best' || q.indexOf('best ') === 0);
        var _qIsTonight = (q === 'tonight' || q.indexOf('tonight ') === 0);
        var _qIsRegionBest = _regionBestRe.test(q);
        var _qIsBareRegion = _bareRegionRe.test(q) || _bareTypingRe.test(q);
        console.log('[mkw-debug] q=', JSON.stringify(q), 'qIsBareRegion=', _qIsBareRegion, 'qIsBest=', _qIsBest, 'qIsTonight=', _qIsTonight);
        console.log('[mkw-debug] _bareRegionRe.source=', JSON.stringify(_bareRegionRe.source));
        console.log('[mkw-debug] _bareRegionRe.toString=', _bareRegionRe.toString());
        console.log('[mkw-debug] _regionPattern=', JSON.stringify(_regionPattern));
        if (_qIsBest || _qIsTonight || _qIsRegionBest || _qIsBareRegion) {
          dropdown.innerHTML = '';
          _items = []; _activeIdx = -1;
          function _renderRegionHints(items, color, borderRgba) {
            items.forEach(function(h) {
              var row = L.DomUtil.create('div', '', dropdown);
              row.style.cssText = 'padding:7px 14px;cursor:pointer;font-size:12px;'
                + 'color:' + color + ';border-bottom:1px solid ' + borderRgba + ';'
                + 'display:flex;justify-content:space-between;align-items:center;';
              var lbl = L.DomUtil.create('span', '', row);
              lbl.textContent = h.label; lbl.style.fontWeight = '700';
              var desc = L.DomUtil.create('span', '', row);
              desc.textContent = h.desc; desc.style.cssText = 'font-size:10px;opacity:0.65;';
              L.DomEvent.on(row, 'click', (function(fn){ return function(){
                inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
                fn();
              }; })(h.fn));
              _items.push(row);  // ← push vào _items để Enter key có thể click
            });
            dropdown.style.display = 'block';
          }
          // Helper: lấy danh sách region khớp với prefix đã gõ (sau keyword "best"/"tonight")
          function _filterRegionsByPrefix(typedAfterKeyword) {
            var prefix = typedAfterKeyword ? typedAfterKeyword.trim() : '';
            if (!prefix) return _REGION_NAMES;
            // Nếu là exact region → chỉ trả về region đó
            if (_REGION_NAMES.indexOf(prefix) !== -1) return [prefix];
            // Không phải exact → filter theo startsWith prefix
            return _REGION_NAMES.filter(function(r){ return r.indexOf(prefix) === 0; });
          }
          if (_qIsRegionBest) {
            var _mRB = q.match(_regionBestRe);
            var _rbRegion = _mRB ? _mRB[1] : null;
            if (_rbRegion) {
              _renderRegionHints([{
                label: _rbRegion + ' best', desc: 'Best night 7d (' + _REGION_LABEL[_rbRegion] + ')',
                fn: (function(rr){ return function(){ window._triggerBest(rr); }; })(_rbRegion)
              }], '#34d399', 'rgba(51,65,85,0.4)');
            }
            return;
          }
          if (_qIsTonight) {
            var _typedTn = q.slice('tonight'.length).trim(); // phần sau "tonight"
            var _regionsTn = _filterRegionsByPrefix(_typedTn);
            var tonightHints = _regionsTn.map(function(r){
              return {label: 'tonight ' + r, desc: 'Best spots tonight (' + _REGION_LABEL[r] + ')',
                       fn: (function(rr){ return function(){ window._triggerTonight(rr); }; })(r)};
            });
            _renderRegionHints(tonightHints, '#fbcfe8', 'rgba(251,207,232,0.2)');
            return;
          }
          if (_qIsBest) {
            var _typedBest = q.slice('best'.length).trim(); // phần sau "best"
            var _regionsBest = _filterRegionsByPrefix(_typedBest);
            var bestHints = _regionsBest.map(function(r){
              return {label: 'best ' + r, desc: 'Best night 7d (' + _REGION_LABEL[r] + ')',
                       fn: (function(rr){ return function(){ window._triggerBest(rr); }; })(r)};
            });
            _renderRegionHints(bestHints, '#34d399', 'rgba(51,65,85,0.4)');
            return;
          }
          // ── Bare region command — rewritten from scratch, mirrors mkw dropdown exactly ──
          var _mBare = q.match(_bareRegionRe);
          var _region = _mBare ? _mBare[1] : (q.match(_bareTypingRe)||[])[1];
          var _suffix = (_mBare && _mBare[2]) ? _mBare[2].trim() : null; // '1'~'6' | null
          var _regionDayLbl = ['Tonight','Tomorrow night','Day after tomorrow','4th night','5th night','6th night'];
          if (_suffix !== null) {
            // Exact command e.g. 'kanto 3' → single clickable row (same as 'mkw 3')
            var _dayNum = parseInt(_suffix);
            _renderRegionHints([{
              label: _region + ' ' + _dayNum,
              desc:  _regionDayLbl[_dayNum - 1] + ' (' + _REGION_LABEL[_region] + ')',
              fn: (function(rr,nn){ return function(){ window._triggerRegionScan(rr,nn); }; })(_region,_dayNum)
            }], '#34d399', 'rgba(51,65,85,0.4)');
            return;
          }
          // 'kanto' (no number) → full menu: kanto best + kanto 1..6 (same shape as 'mkw' bare menu)
          var _regionHints = [{
            label: _region + ' best', desc: 'Best night 7d (' + _REGION_LABEL[_region] + ')',
            fn: (function(rr){ return function(){ window._triggerBest(rr); }; })(_region)
          }];
          for (var _rn = 1; _rn <= 6; _rn++) {
            _regionHints.push({label: _region + ' ' + _rn, desc: _regionDayLbl[_rn - 1] + ' (' + _REGION_LABEL[_region] + ')',
              fn: (function(rr,nn){ return function(){ window._triggerRegionScan(rr,nn); }; })(_region,_rn)});
          }
          _renderRegionHints(_regionHints, '#34d399', 'rgba(51,65,85,0.4)');
          return;
        }

        // ── mkw commands (private): 'mkw 1'~'mkw 6' / 'mkw best' ──────────────
        if (/^mkw(\s+(best|[1-6]))?$/.test(q)) {
          dropdown.innerHTML = ''; _items = []; _activeIdx = -1;
          var _mkwHints = [];
          if (q === 'mkw' || q === 'mkw ') {
            // show full menu
            _mkwHints.push({label:'mkw best', desc:'Best night 7d (My locations)', fn:function(){ window._triggerMkwBest(); }});
            var _mkwDl = ['Tonight','Tomorrow night','Day after tomorrow','4th night','5th night','6th night'];
            for (var _mi=1; _mi<=6; _mi++) {
              _mkwHints.push({label:'mkw '+_mi, desc:_mkwDl[_mi-1]+' (My locations)',
                fn:(function(dd){ return function(){ window._triggerMkwScan(dd); }; })(_mi)});
            }
          } else if (q === 'mkw best') {
            _mkwHints.push({label:'mkw best', desc:'Best night 7d (My locations)', fn:function(){ window._triggerMkwBest(); }});
          } else {
            var _mkwN = parseInt(q.replace('mkw','').trim());
            var _mkwDl2 = ['Tonight','Tomorrow night','Day after tomorrow','4th night','5th night','6th night'];
            _mkwHints.push({label:'mkw '+_mkwN, desc:_mkwDl2[_mkwN-1]+' (My locations)',
              fn:(function(dd){ return function(){ window._triggerMkwScan(dd); }; })(_mkwN)});
          }
          _mkwHints.forEach(function(h){
            var row = L.DomUtil.create('div','',dropdown);
            row.style.cssText = 'padding:7px 14px;cursor:pointer;font-size:12px;'
              +'color:#a78bfa;border-bottom:1px solid rgba(167,139,250,0.25);'
              +'display:flex;justify-content:space-between;align-items:center;';
            var lbl=L.DomUtil.create('span','',row); lbl.textContent=h.label; lbl.style.fontWeight='700';
            var desc=L.DomUtil.create('span','',row); desc.textContent=h.desc; desc.style.cssText='font-size:10px;opacity:0.65;';
            L.DomEvent.on(row,'click',(function(fn){ return function(){
              inp.value=''; clr.style.display='none'; dropdown.style.display='none'; fn();
            }; })(h.fn));
            _items.push(row);
          });
          dropdown.style.display = 'block';
          return;
        }
        // Translate any kanji substrings in the query to their romaji alias
        var translations = [];
        for (var kanji in _ALIAS) {
          if (qRaw.indexOf(kanji) !== -1) {
            translations.push(_ALIAS[kanji].toLowerCase());
          }
        }

        var results = _DB.filter(function(item){
          var nl = item.name.toLowerCase() + ' ' + (item.area || '').toLowerCase();
          if (nl.indexOf(q) !== -1) return true;
          for (var i = 0; i < translations.length; i++) {
            if (nl.indexOf(translations[i]) !== -1) return true;
          }
          return false;
        });
        _buildDropdown(results);
        _placesSearch(q);
      });

      L.DomEvent.on(inp, 'keydown', function(e){
        if (e.key === 'Enter') {
          e.preventDefault();
          // ── Hidden SCAN trigger: "<region>" / "<region> N" / "best <region>" / "tonight <region>" + Enter ──
          var _sv = inp.value.trim().toLowerCase().replace(/\u00A0/g, ' ').replace(/\s+/g, ' ');
          if (_sv === 'off') {
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerOff === 'function') window._triggerOff();
            return;
          }
          if (_sv === 'help') {
            // "help" chỉ hiển thị gợi ý, không thực hiện hành động khi Enter
            return;
          }
          var _RN = ['hokkaido','tohoku','kanto','chubu','kansai','chugoku','shikoku','kyushu','okinawa','japan'];
          var _rgx = '(' + _RN.join('|') + ')';
          var _mTonight = _sv.match(new RegExp('^tonight( ' + _rgx + ')?$'));
          if (_mTonight) {
            var _rTn = _mTonight[2] || 'kanto';
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerTonight === 'function') window._triggerTonight(_rTn);
            return;
          }
          var _mBest = _sv.match(new RegExp('^best( ' + _rgx + ')?$'));
          if (_mBest) {
            var _rBest = _mBest[2] || 'kanto';
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerBest === 'function') window._triggerBest(_rBest);
            return;
          }
          var _mScan = _sv.match(new RegExp('^' + _rgx + ' ([1-6])$'));
          if (_mScan) {
            var _rScan = _mScan[1];
            var _days = parseInt(_mScan[2]);
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerRegionScan === 'function') window._triggerRegionScan(_rScan, _days);
            return;
          }
          var _mRegionBest = _sv.match(new RegExp('^' + _rgx + ' best$'));
          if (_mRegionBest) {
            var _rRB = _mRegionBest[1];
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerBest === 'function') window._triggerBest(_rRB);
            return;
          }
          // Defensive fallback: "tonight ..." / "best ..." that didn't parse cleanly above
          // (e.g. unexpected whitespace) still triggers rather than falling through to geocode.
          if (/^tonight(\s|$)/.test(_sv)) {
            var _rTnFb = 'kanto';
            for (var _i = 0; _i < _RN.length; _i++) { if (_sv.indexOf(_RN[_i]) !== -1) { _rTnFb = _RN[_i]; break; } }
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerTonight === 'function') window._triggerTonight(_rTnFb);
            return;
          }
          if (/^best(\s|$)/.test(_sv)) {
            var _rBestFb = 'kanto';
            for (var _j = 0; _j < _RN.length; _j++) { if (_sv.indexOf(_RN[_j]) !== -1) { _rBestFb = _RN[_j]; break; } }
            inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
            if (typeof window._triggerBest === 'function') window._triggerBest(_rBestFb);
            return;
          }
          // mkw commands in keydown
          if (/^mkw\s+best$/.test(_sv)) {
            inp.value=''; clr.style.display='none'; dropdown.style.display='none';
            if (typeof window._triggerMkwBest==='function') window._triggerMkwBest();
            return;
          }
          var _mkwMatch = _sv.match(/^mkw\s+([1-6])$/);
          if (_mkwMatch) {
            inp.value=''; clr.style.display='none'; dropdown.style.display='none';
            if (typeof window._triggerMkwScan==='function') window._triggerMkwScan(parseInt(_mkwMatch[1]));
            return;
          }
          if (dropdown.style.display === 'none') {
            // Dropdown ẩn nhưng có thể là region command → check trước khi return
            var _mScanH = _sv.match(new RegExp('^' + _rgx + ' ([1-6])$'));
            if (_mScanH) {
              var _rScanH = _mScanH[1];
              var _daysH = parseInt(_mScanH[2]);
              inp.value = ''; clr.style.display = 'none';
              if (typeof window._triggerRegionScan === 'function') window._triggerRegionScan(_rScanH, _daysH);
            }
            return;
          }
          if (_activeIdx >= 0 && _activeIdx < _items.length) {
            _items[_activeIdx].click();
          } else {
            // Last-resort: nếu dropdown đang hiện nhưng không có item được chọn,
            // thử match region command một lần nữa trước khi geocode
            var _RN2 = ['hokkaido','tohoku','kanto','chubu','kansai','chugoku','shikoku','kyushu','okinawa','japan'];
            var _rgx2 = '(' + _RN2.join('|') + ')';
            var _mScan2 = _sv.match(new RegExp('^' + _rgx2 + ' ([1-6])$'));
            if (_mScan2) {
              var _rScan2 = _mScan2[1];
            var _days2 = parseInt(_mScan2[2]);
              inp.value = ''; clr.style.display = 'none'; dropdown.style.display = 'none';
              if (typeof window._triggerRegionScan === 'function') window._triggerRegionScan(_rScan2, _days2);
              return;
            }
            dropdown.style.display = 'none';
            _geocodeAndFly(inp.value.trim());
          }
          return;
        }
        if (dropdown.style.display === 'none') return;
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          _highlight(Math.min(_activeIdx + 1, _items.length - 1));
          if (_items[_activeIdx]) _items[_activeIdx].scrollIntoView({block:'nearest'});
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          _highlight(Math.max(_activeIdx - 1, 0));
          if (_items[_activeIdx]) _items[_activeIdx].scrollIntoView({block:'nearest'});
        } else if (e.key === 'Escape') {
          dropdown.style.display = 'none';
        }
      });

      // Close dropdown when clicking outside
      map.on('click', function(){ dropdown.style.display = 'none'; _closePanel(); });

      return wrapper;
    }
  });
  new SearchCtrl().addTo({{ this._parent.get_name() }});
  L.control.zoom({ position: 'topright' }).addTo({{ this._parent.get_name() }});
  // ── ☄️ Thông báo sự kiện thiên văn (mưa sao băng…) — góc trái dưới Map, chỉ hiện 1 lần mỗi lần mở trang ──
  (function(map){
    try {
      var _PE = window.parent;
      if (_PE.__astroEvtShown) return;
      _PE.__astroEvtShown = true;
      var _TZ = 9;
      var _SH = [
        ['Quadrantids', 1, 3, 80, 230.1, 48.9, 'Boötes'], ['Lyrids', 4, 22, 18, 271.4, 33.6, 'Lyra'],
        ['Eta Aquariids', 5, 5, 50, 338.0, -1.0, 'Aquarius'], ['Delta Aquariids', 7, 30, 25, 339.0, -16.4, 'Aquarius'],
        ['Perseids', 8, 12, 100, 48.0, 58.0, 'Perseus'], ['Draconids', 10, 8, 10, 262.0, 54.0, 'Draco'],
        ['Orionids', 10, 21, 20, 95.0, 15.8, 'Orion'], ['Taurids', 11, 5, 5, 52.0, 14.0, 'Taurus'],
        ['Leonids', 11, 17, 15, 152.0, 22.0, 'Leo'], ['Geminids', 12, 14, 150, 112.0, 32.5, 'Gemini'],
        ['Ursids', 12, 22, 10, 217.0, 75.8, 'Ursa Minor']
      ];
      var _now = new Date(), _best = null;
      _SH.forEach(function(s){
        [_now.getFullYear() - 1, _now.getFullYear(), _now.getFullYear() + 1].forEach(function(y){
          var pk = Date.UTC(y, s[1] - 1, s[2], 12 - _TZ, 0, 0);
          var d = (pk - _now.getTime()) / 86400000;
          if (d >= -3 && d <= 10 && (!_best || Math.abs(d) < Math.abs(_best.d))) _best = {s: s, d: d, pk: pk};
        });
      });
      if (!_best) return;
      var _c = map.getCenter(), _lat = _c.lat, _lon = _c.lng, _R = Math.PI / 180;
      function _alt(ra, dec, t){
        var d = (t / 86400000 + 2440587.5) - 2451545.0, gst = (280.46061837 + 360.98564736629 * d) % 360, ha = (gst + _lon - ra) * _R;
        var sa = Math.sin(dec * _R) * Math.sin(_lat * _R) + Math.cos(dec * _R) * Math.cos(_lat * _R) * Math.cos(ha);
        var al = Math.asin(sa) / _R;
        var az = Math.atan2(-Math.sin(ha) * Math.cos(dec * _R), Math.sin(dec * _R) * Math.cos(_lat * _R) - Math.cos(dec * _R) * Math.sin(_lat * _R) * Math.cos(ha)) / _R;
        return [al, (az + 360) % 360];
      }
      function _dir(a){ return ['N','NE','E','SE','S','SW','W','NW'][Math.round(a / 45) % 8]; }
      var _pd = new Date(_best.pk), _bt = null, _rise = null, _prev = null;
      var _base = Date.UTC(_pd.getUTCFullYear(), _pd.getUTCMonth(), _pd.getUTCDate(), 0 - _TZ, 0, 0);
      for (var h = 18; h <= 29.01; h += 0.5) {
        var t = _base + h * 3600000, a = _alt(_best.s[4], _best.s[5], t);
        if (_rise === null && a[0] >= 0 && (_prev === null || _prev < 0)) _rise = [h, a[1]];
        if (!_bt || a[0] > _bt[1]) _bt = [h, a[0], a[1]];
        _prev = a[0];
      }
      var _hh = function(h){ h = h % 24; var H = Math.floor(h), M = Math.round((h - H) * 60); if (M === 60) { H++; M = 0; } return (H < 10 ? '0' : '') + H + ':' + (M < 10 ? '0' : '') + M; };
      var _ph = (((_base / 86400000 + 2440587.5) - 2451550.1) / 29.530588853) % 1; if (_ph < 0) _ph += 1;
      var _ill = Math.round((1 - Math.cos(2 * Math.PI * _ph)) / 2 * 100);
      var _mq = _ill < 25 ? ['dark sky ✓', '#6ee7b7'] : (_ill < 55 ? ['some moonlight', '#fcd34d'] : ['bright moon ✗', '#fca5a5']);
      var _dd = Math.round(_best.d), _dl = _dd === 0 ? 'peaks today' : (_dd > 0 ? 'peaks in ' + _dd + ' day' + (_dd > 1 ? 's' : '') : 'peaked ' + (-_dd) + ' day' + (_dd < -1 ? 's' : '') + ' ago');
      var _wd = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][new Date(_best.pk + _TZ * 3600000).getUTCDay()];
      var EV = L.Control.extend({
        options: {position: 'bottomleft'},
        onAdd: function(){
          var d = L.DomUtil.create('div', '');
          d.style.cssText = 'margin:0 0 26px 6px;width:236px;padding:8px 26px 8px 10px;border-radius:14px;color:#f1f5f9;'
            + 'font:11px/1.35 Inter,system-ui,-apple-system,sans-serif;background:rgba(15,23,42,0.14);border:1px solid rgba(255,255,255,0.16);'
            + '-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);box-shadow:0 6px 22px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.14);'
            + 'transition:opacity .6s;';
          d.innerHTML = '<div style="font-weight:700;font-size:12px;color:#fcd34d">☄️ ' + _best.s[0] + ' meteor shower</div>'
            + '<div>' + _dl + ' · ' + _wd + ' ' + _best.s[1] + '/' + _best.s[2] + ' · up to ~' + _best.s[3] + '/h</div>'
            + '<div>Moon ' + _ill + '% · <span style="color:' + _mq[1] + '">' + _mq[0] + '</span></div>'
            + '<div style="color:#cbd5e1">Radiant in ' + _best.s[6] + (_rise ? ': rises ~' + _hh(_rise[0]) + ' (' + _dir(_rise[1]) + ')' : '')
            + (_bt && _bt[1] > 0 ? ', highest ~' + _hh(_bt[0]) + ' (' + Math.round(_bt[1]) + '° ' + _dir(_bt[2]) + ')' : ', not visible tonight') + '</div>';
          var x = document.createElement('span'); x.textContent = '✕';
          x.style.cssText = 'position:absolute;top:5px;right:9px;cursor:pointer;color:#cbd5e1;font-size:11px;';
          d.appendChild(x);
          L.DomEvent.on(x, 'click', function(e){ L.DomEvent.stop(e); d.style.display = 'none'; });
          L.DomEvent.disableClickPropagation(d);
          setTimeout(function(){ d.style.opacity = '0'; setTimeout(function(){ d.style.display = 'none'; }, 700); }, 30000);
          return d;
        }
      });
      map.addControl(new EV());
    } catch (e) {}
  })({{ this._parent.get_name() }});
})();
{% endmacro %}
""")

class _SearchControl(MacroElement):
    def __init__(self, loc_list="[]", alias_dict="{}", has_results=False, region_json="{}"):
        super().__init__()
        self._name = '_SearchControl'
        self.region_json = region_json
        self.has_results = bool(has_results)
        self._template = _SEARCH_CTRL_TEMPLATE
        self.loc_list = loc_list
        self.alias_dict = alias_dict

_region_json = _json.dumps({
    "map": {_p: _rk for _rk, _ps in _REGIONS.items() for _p in _ps},
    "order": list(_REGION_ORDER),
    "labels": {_rk: _REGION_LABELS.get(_rk, _rk) for _rk in _REGION_ORDER},
}, ensure_ascii=False)
_SearchControl(loc_list=_loc_js_list, alias_dict=_kanji_alias_js, region_json=_region_json,
               has_results=bool(st.session_state._scan_result is not None or st.session_state.get("_ai_rings"))).add_to(m)

# ── CSS cho tooltip (hover) ────────────────────────────────────────────────────
_TT_JS = """
/* iframe được kéo cao hơn lúc khởi tạo (575→600px) → báo Leaflet đo lại kích thước để tile phủ kín, hết dải trắng */
(function(){
  function fix(){
    for (var k in window){ try{ var o = window[k]; if (o && typeof L !== 'undefined' && o instanceof L.Map) o.invalidateSize(false); }catch(e){} }
  }
  [0,200,600,1500,3000].forEach(function(t){ setTimeout(fix,t); });
  /* chỉ 1 tooltip (ảnh + info) tại 1 thời điểm; kéo/zoom map thì đóng hết (tránh chồng 2-4 popup khi lướt chuột) */
  function maps(){ var a=[]; for (var k in window){ try{ var o=window[k]; if (o && typeof L !== 'undefined' && o instanceof L.Map && a.indexOf(o)<0) a.push(o); }catch(e){} } return a; }
  function closeAll(map, keep){
    map.eachLayer(function(l){ try{ if (l !== keep && l.getTooltip && l.getTooltip() && l.isTooltipOpen && l.isTooltipOpen()) l.closeTooltip(); }catch(e){} });
    document.querySelectorAll('.leaflet-tooltip').forEach(function(el){ if (!keep || !keep.getTooltip || el !== (keep.getTooltip()||{})._container) el.remove(); });
  }
  function wire(){
    maps().forEach(function(map){
      if (map.__ttWired) return; map.__ttWired = true;
      map.on('tooltipopen', function(e){ closeAll(map, e.tooltip && e.tooltip._source); });
      map.on('movestart zoomstart dragstart', function(){ closeAll(map, null); });
    });
  }
  var _n = 0, _iv = setInterval(function(){ wire(); fix(); if (++_n > 100) clearInterval(_iv); }, 400);   // map có thể dựng muộn → thử lại tới ~40s
  window.addEventListener('load', fix); window.addEventListener('resize', fix);
})();
"""
m.get_root().html.add_child(folium.Element("""
<style>
.leaflet-tooltip {
    background: white !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25) !important;
    padding: 6px !important;
    max-width: 240px !important;
}
.leaflet-tooltip::before { display: none !important; }
.leaflet-control-attribution { display: none !important; }
/* ô Search + menu: sát mép trên-trái của map; nút +/− sát mép trên-phải */
.leaflet-top.leaflet-left .leaflet-control { margin: 0 !important; }
.leaflet-top.leaflet-right .leaflet-control { margin: 6px 6px 0 0 !important; }
select { color-scheme: dark; }
select option { background-color: #0f172a; color: #e2e8f0; }
.astro-menu-panel, .astro-search-list { scrollbar-width: none; -ms-overflow-style: none; }
.astro-menu-panel::-webkit-scrollbar, .astro-search-list::-webkit-scrollbar { display: none; }
.leaflet-control-zoom { border: 1px solid rgba(255,255,255,0.10) !important; border-radius: 12px !important; overflow: hidden; box-shadow: none !important; background: transparent !important; }
.leaflet-control-zoom a { background: rgba(15,23,42,0.0) !important; -webkit-backdrop-filter: none; backdrop-filter: none; text-shadow: 0 0 4px rgba(0,0,0,.8); color: #f1f5f9 !important; border-bottom: 1px solid rgba(255,255,255,0.14) !important;
    -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); }
.leaflet-control-zoom a:hover { background: rgba(251,191,36,0.30) !important; }
/* map bên trong luôn lấp đầy khung iframe (desktop 600px, phone 520px) */
html, body { height: 100% !important; }
#map_div, #map_div2 { height: 100vh !important; }
/* ── Điện thoại (map hẹp). Desktop giữ nguyên. ── */
@media (max-width: 600px) {
    /* popup ảnh + info: thu còn ~55% (cả chữ) */
    .leaflet-tooltip { padding: 3px !important; }
    .leaflet-tooltip > div { zoom: 0.55; }
    .astro-menu-panel, .astro-search-list { zoom: 0.85; }
    /* sát mép trái / trên */
    .leaflet-top.leaflet-right .leaflet-control { margin: 3px 3px 0 0 !important; }
    /* nút + − nhỏ, mờ */
    .leaflet-control-zoom { opacity: 0.3; }
    .leaflet-control-zoom a { width: 22px !important; height: 22px !important; line-height: 22px !important; font-size: 14px !important; }
    /* ô Search ngắn hơn, danh sách địa điểm thu còn 65% */
    .astro-search-row { padding: 2px 5px !important; }
    .astro-search-row input { width: 82px !important; font-size: 10px !important; }
    .astro-search-list { zoom: 0.65; top: 40px !important; min-width: 280px !important; max-height: 420px !important; }
}
</style>
"""))

# ── LOCATION MARKERS ──────────────────────────────────────────────────────────
import os, base64

@st.cache_data(show_spinner=False, max_entries=512)
def _get_loc_image_b64(loc_name: str):
    """Tìm ảnh theo số thứ tự ở đầu tên địa danh (vd: '23. Hoshinomura...' → tìm images/23.*).
    Trả về (base64_string, mime_type) hoặc (None, None) nếu không tìm thấy.
    TỐI ƯU: ảnh gốc được thu nhỏ thành thumbnail JPEG nhẹ (~10-20KB) rồi cache lại,
    nên mỗi lần rerun không phải đọc đĩa + encode lại, và HTML của map nhẹ đi rất nhiều."""
    num = loc_name.split(".")[0].strip()
    img_dir = os.path.join(os.path.dirname(__file__), "images")
    if not os.path.isdir(img_dir):
        return None, None
    for ext, mime in [("jpg","image/jpeg"),("jpeg","image/jpeg"),("png","image/png"),("webp","image/webp")]:
        path = os.path.join(img_dir, f"{num}.{ext}")
        if not os.path.isfile(path):
            continue
        try:
            import io
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(path))
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (255, 255, 255))
                bg.paste(im, mask=im.split()[-1])
                im = bg
            else:
                im = im.convert("RGB")
            im.thumbnail((330, 220))          # hiển thị 220px → 330px là đủ nét cho màn hình retina
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=70, optimize=True, progressive=True)
            return base64.b64encode(buf.getvalue()).decode(), "image/jpeg"
        except Exception:                      # lỗi Pillow → dùng ảnh gốc như cũ
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode(), mime
    return None, None

_selected_marker_args = None  # lưu lại marker được chọn, vẽ sau cùng để nổi lên trên

# ── Region color map — mỗi vùng 1 màu riêng để phân biệt trên map ─────────────
# prefecture → (normal_color, selected_color, selected_glow)
_PREF_REGION_COLOR = {
    # Hokkaido — ice blue
    "Hokkaido":    ("#67E8F9", "#00FFFF", "drop-shadow(0 0 7px #67E8F9)"),
    # Tohoku — soft violet
    "Aomori":      ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    "Iwate":       ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    "Miyagi":      ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    "Akita":       ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    "Yamagata":    ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    "Fukushima":   ("#C084FC", "#D946EF", "drop-shadow(0 0 7px #C084FC)"),
    # Kanto — cyan (giữ màu cũ vì quen)
    "Tokyo":       ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Kanagawa":    ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Chiba":       ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Saitama":     ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Ibaraki":     ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Tochigi":     ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    "Gunma":       ("#22D3EE", "#00FFFF", "drop-shadow(0 0 7px cyan)"),
    # Chubu — lime green
    "Niigata":     ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Toyama":      ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Ishikawa":    ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Fukui":       ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Yamanashi":   ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Nagano":      ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Gifu":        ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Shizuoka":    ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    "Aichi":       ("#86EFAC", "#4ADE80", "drop-shadow(0 0 7px #86EFAC)"),
    # Kansai — amber/gold
    "Osaka":       ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Kyoto":       ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Hyogo":       ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Nara":        ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Shiga":       ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Wakayama":    ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    "Mie":         ("#FCD34D", "#FFD700", "drop-shadow(0 0 6px gold)"),
    # Chugoku — orange
    "Tottori":     ("#FB923C", "#FF6A00", "drop-shadow(0 0 7px #FB923C)"),
    "Shimane":     ("#FB923C", "#FF6A00", "drop-shadow(0 0 7px #FB923C)"),
    "Okayama":     ("#FB923C", "#FF6A00", "drop-shadow(0 0 7px #FB923C)"),
    "Hiroshima":   ("#FB923C", "#FF6A00", "drop-shadow(0 0 7px #FB923C)"),
    "Yamaguchi":   ("#FB923C", "#FF6A00", "drop-shadow(0 0 7px #FB923C)"),
    # Shikoku — pink
    "Tokushima":   ("#F9A8D4", "#F472B6", "drop-shadow(0 0 7px #F9A8D4)"),
    "Kagawa":      ("#F9A8D4", "#F472B6", "drop-shadow(0 0 7px #F9A8D4)"),
    "Ehime":       ("#F9A8D4", "#F472B6", "drop-shadow(0 0 7px #F9A8D4)"),
    "Kochi":       ("#F9A8D4", "#F472B6", "drop-shadow(0 0 7px #F9A8D4)"),
    # Kyushu — red/coral
    "Fukuoka":     ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Saga":        ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Nagasaki":    ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Kumamoto":    ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Oita":        ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Miyazaki":    ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    "Kagoshima":   ("#FCA5A5", "#F87171", "drop-shadow(0 0 7px #FCA5A5)"),
    # Okinawa — warm yellow-green
    "Okinawa":     ("#BEF264", "#A3E635", "drop-shadow(0 0 7px #BEF264)"),
}
_DEFAULT_COLOR = ("#FFA500", "#FFD700", "drop-shadow(0 0 6px gold)")

def _get_star_colors(loc_name):
    """Extract prefecture from loc name (last segment after last comma) and return colors."""
    parts = loc_name.rsplit(",", 1)
    pref = parts[-1].strip() if len(parts) > 1 else ""
    return _PREF_REGION_COLOR.get(pref, _DEFAULT_COLOR)

# ── Mọi ngôi sao vẽ CÙNG 1 kiểu, KHÔNG phụ thuộc địa điểm đang chọn ───────────────────────────
# Lý do: streamlit-folium dùng hash của JS làm key component → JS đổi (vì đổi sao được chọn) là map bị
# tạo lại từ đầu (reload + nhảy về giữa). Nay việc tô sáng sao được chọn / nhãn / ghim 📍 / tooltip tự hiện
# do JS trong map làm (nhận lệnh qua cầu nối parent.__astroSel, xem _mkw_comp.html phía dưới) → map KHÔNG reload.
_TIP_SECONDS = 3.5
m.get_root().html.add_child(folium.Element("""<style>
@keyframes star-pulse-sel {0%,100%{transform:scale(1);opacity:1;}50%{transform:scale(1.35);opacity:0.55;}}
.selected-star-marker { z-index: 999999 !important; }
</style>"""))
_astro_mk_reg = []
for loc_name, loc_coords in LOCATION_DATABASE.items():
    _nc, _sc, _sg = _get_star_colors(loc_name)
    b64, mime = _get_loc_image_b64(loc_name)
    if b64:
        img_html = (f'<img src="data:{mime};base64,{b64}" '
                    f'style="width:220px;max-height:150px;object-fit:cover;border-radius:6px;'
                    f'display:block;margin-bottom:6px;">')
    else:
        img_html = ""
    _loc_label = _strip_loc_num(loc_name)
    _label_fs = 13 if len(_loc_label) <= 28 else (11 if len(_loc_label) <= 38 else 9.5)
    tooltip_html = (f'<div style="font-family:sans-serif;font-size:{_label_fs}px;font-weight:600;'
                    f'color:#1e293b;max-width:230px;line-height:1.35;'
                    f'white-space:normal;word-break:break-word;overflow-wrap:break-word;">'
                    f'{img_html}{_loc_label}</div>')
    _k = f"{loc_coords[0]:.4f},{loc_coords[1]:.4f}"
    _star_html = (
        f'<div class="astro-star" data-k="{_k}" data-nc="{_nc}" data-sc="{_sc}" data-sg="{_sg}" '
        f'style="font-size:16px;color:{_nc};text-shadow:0 0 4px rgba(0,0,0,0.9);filter:none;'
        f'cursor:pointer;line-height:1;font-family:serif;">★</div>'
    )
    _mk = folium.Marker(
        loc_coords,
        icon=folium.DivIcon(
            html=_star_html,
            icon_size=(24,24), icon_anchor=(12,12)),
        tooltip=folium.Tooltip(tooltip_html, sticky=False, offset=(20, -10), parse_html=False),
    ).add_to(m)
    _astro_mk_reg.append(f"window.__astroMk['{_k}']={_mk.get_name()};")

_ASTRO_SEL_JS = """
(function(){
  // Bộ đếm số lần JS map được chạy (= số lần map bị dựng lại). Mở trang với ?astrodbg=1 để hiện badge góc map.
  try {
    var _P0 = window.parent; _P0.__astroMounts = (_P0.__astroMounts || 0) + 1;
    if ((_P0.location.search || '').indexOf('astrodbg=1') >= 0) {
      var _b = document.createElement('div');
      _b.textContent = 'map mounts: ' + _P0.__astroMounts;
      _b.style.cssText = 'position:absolute;right:6px;bottom:24px;z-index:99999;background:rgba(0,0,0,0.8);color:#4ade80;font:11px monospace;padding:2px 6px;border-radius:4px;pointer-events:none;';
      document.body.appendChild(_b); window.__astroDbg = _b;
    }
  } catch (e) {}
  window.__astroMk = {};
  try { __MAP__.getContainer().style.background = '#0b1220'; } catch (e) {}   // chờ tải ảnh: nền tối thay vì trắng
  var _pre = {};
  function prefetchTiles(rings){   // tải sẵn vào cache trình duyệt ảnh nền quanh từng địa điểm, ở mức zoom đang xem
    try {
      var map = __MAP__, size = map.getSize();
      map.eachLayer(function(l){
        if (!(l instanceof L.TileLayer) || l._tileZoom === undefined || l.options.opacity === 0) return;
        var ts = l.getTileSize().x, z = l._tileZoom;
        (rings || []).forEach(function(r){
          var c = map.project([r[0], r[1]], z), half = size.divideBy(2 * Math.pow(2, map.getZoom() - z));
          var a = c.subtract(half).divideBy(ts).floor(), b = c.add(half).divideBy(ts).floor(), n = 0;
          for (var x = a.x; x <= b.x; x++) for (var y = a.y; y <= b.y && n < 40; y++, n++) {
            var pt = L.point(x, y); pt.z = z;
            var url = l.getTileUrl(pt);
            if (!_pre[url]) { _pre[url] = new Image(); _pre[url].src = url; }
          }
        });
      });
    } catch (e) {}
  }
  var _cm = null, _tipMk = null, _tipT = null, _rl = [], _rsig = '';
  function setStar(el, on){
    var ic = el.closest ? el.closest('.leaflet-marker-icon') : null;
    if (on) {
      el.style.fontSize = '22px'; el.style.color = el.getAttribute('data-sc');
      el.style.filter = el.getAttribute('data-sg') || 'none';
      el.style.animation = 'star-pulse-sel 1.1s ease-in-out infinite';
      el.style.transformOrigin = 'center'; el.style.display = 'inline-block';
      el.style.position = 'relative'; el.style.zIndex = '10000';
      if (ic) ic.classList.add('selected-star-marker');
    } else {
      el.style.fontSize = '16px'; el.style.color = el.getAttribute('data-nc'); el.style.filter = 'none';
      el.style.animation = ''; el.style.display = ''; el.style.position = ''; el.style.zIndex = '';
      if (ic) ic.classList.remove('selected-star-marker');
    }
  }
  function mkPin(ll){
    return L.marker(ll, {icon: L.divIcon({
      html: '<div style="font-size:28px;line-height:1;filter:drop-shadow(0 0 6px rgba(255,50,50,0.9));cursor:pointer;">&#128205;</div>',
      iconSize: [32, 32], iconAnchor: [10, 30], className: 'empty'})});
  }
  function apply(sel){
    try {
      if (!sel) return;
      try {   // vòng tròn nhấp nháy của kết quả AI — vẽ/xoá bằng JS, không cần dựng lại map
        var _rs = JSON.stringify(sel.rings || []);
        if (_rs !== _rsig) {
          _rsig = _rs;
          if (!document.getElementById('astro-ring-css')) {
            var _st = document.createElement('style'); _st.id = 'astro-ring-css';
            _st.textContent = '@keyframes great-night-pulse{0%{transform:translate(-50%,-50%) scale(0.6);opacity:0.9;}70%{transform:translate(-50%,-50%) scale(2.2);opacity:0;}100%{transform:translate(-50%,-50%) scale(0.6);opacity:0;}}.great-night-ring{pointer-events:none!important;overflow:visible!important;}';
            document.head.appendChild(_st);
          }
          for (var _k = 0; _k < _rl.length; _k++) { try { __MAP__.removeLayer(_rl[_k]); } catch (e) {} }
          _rl = [];
          (sel.rings || []).forEach(function(r){
            _rl.push(L.marker([r[0], r[1]], {interactive: false, keyboard: false, icon: L.divIcon({
              html: '<div style="position:absolute;top:0;left:0;width:64px;height:64px;border-radius:50%;border:3px solid #67e8f9;box-shadow:0 0 14px rgba(103,232,249,0.85);animation:great-night-pulse 1.8s ease-out infinite;pointer-events:none;"></div>',
              iconSize: [0, 0], iconAnchor: [0, 0], className: 'great-night-ring'})}).addTo(__MAP__));
          });
        }
      } catch (e) {}
      setTimeout(function(){ prefetchTiles(sel.rings); }, 1200);
      var key = sel.k || '';
      if (window.__astroDbg) { window.__astroDbg.textContent = 'mounts: ' + window.parent.__astroMounts + ' | sel: ' + (key || 'free') + ' | apply#' + (window.__astroN = (window.__astroN || 0) + 1); }
      try {
        var els = document.querySelectorAll('.astro-star');
        for (var i = 0; i < els.length; i++) {
          var on = !!key && els[i].getAttribute('data-k') === key;
          if (on !== (els[i].getAttribute('data-on') === '1')) { setStar(els[i], on); els[i].setAttribute('data-on', on ? '1' : '0'); }
        }
      } catch (e) {}
      try { if (window.__astroLabel) window.__astroLabel(sel.name, sel.lat, sel.lon); } catch (e) {}   // lỗi ở đây KHÔNG được chặn việc vẽ 📍 bên dưới
      var map = __MAP__;
      if (_cm) { try { map.removeLayer(_cm); } catch (e) {} _cm = null; }
      if (!key) {
        _cm = mkPin([sel.lat, sel.lon]).addTo(map);
        _cm.bindTooltip('📍 ' + sel.name, {sticky: true});
      }
      var P = window.parent, tok = String(sel.tok || 0);
      if (sel.tok && String(P.__astroTipTok || '') !== tok) {
        P.__astroTipTok = tok;
        if (window.matchMedia('(hover: none), (pointer: coarse)').matches) {
          var mk = key ? window.__astroMk[key] : _cm;
          if (mk) {
            if (_tipT) clearTimeout(_tipT);
            if (_tipMk && _tipMk !== mk) { try { _tipMk.closeTooltip(); } catch (e) {} }
            setTimeout(function(){ try { mk.openTooltip(); } catch (e) {} }, 150);
            _tipMk = mk;
            _tipT = setTimeout(function(){ try { mk.closeTooltip(); } catch (e) {} }, (sel.sec || 3.5) * 1000);
          }
        }
      }
    } catch (e) {}
  }
  // 📍 hiện NGAY khi click vào chỗ trống (không chờ Python) — apply() phía trên sẽ thay bằng ghim có tooltip khi dữ liệu về.
  try {
    var _imap = __MAP__;
    _imap.on('click', function(ev){
      try {
        if (!ev || !ev.originalEvent || !ev.latlng || ev.latlng.lat > 80) return;   // bỏ qua click giả (scan/tìm kiếm)
        if (_cm) { try { _imap.removeLayer(_cm); } catch (e) {} _cm = null; }
        _cm = mkPin(ev.latlng).addTo(_imap);
      } catch (e) {}
    });
  } catch (e) {}
  setTimeout(function(){
    try { __REG__ } catch (e) {}
    try {
      var P = window.parent;
      if (P.__astroSelH) { try { P.removeEventListener('astro-sel', P.__astroSelH); } catch (e1) {} }
      var h = function(){ try { apply(P.__astroSel); } catch (e2) {} };
      P.__astroSelH = h; P.addEventListener('astro-sel', h);
      h(); setTimeout(h, 600); setTimeout(h, 1800);
    } catch (e) {}
  }, 60);
})();
"""
class _AstroSelJS(MacroElement):
    """JS chọn-địa-điểm chạy trong map. PHẢI là phần tử con của map (MacroElement có macro script):
    streamlit-folium chỉ lấy JS từ m._children, KHÔNG lấy get_root().script."""
    def __init__(self, js_body):
        super().__init__()
        self._name = '_AstroSelJS'
        self._template = Template("{% macro script(this, kwargs) %}{{ this.js_body }}{% endmacro %}")
        self.js_body = js_body

_AstroSelJS(_ASTRO_SEL_JS.replace("__MAP__", m.get_name()).replace("__REG__", "".join(_astro_mk_reg))).add_to(m)
_AstroSelJS(_TT_JS).add_to(m)

is_bookmark = any(abs(c[0]-st.session_state.lat)<0.001 and abs(c[1]-st.session_state.lon)<0.001
                  for c in LOCATION_DATABASE.values())

# ── Ring helpers (dùng chung cho Scan + AI) ──────────────────────────────────
# ── Ring helper — CSS injected once, ring div absolutely centered on the coordinate ──
# icon_size=(0,0) / icon_anchor=(0,0): Leaflet places the DivIcon origin exactly at
# the lat/lon pixel. The ring div uses position:absolute + transform:translate(-50%,-50%)
# to center itself around that origin — no offset from <style> tags possible.
_ring_css = (
    '<style>'
    '@keyframes great-night-pulse {'
    '0%{transform:translate(-50%,-50%) scale(0.6);opacity:0.9;}'
    '70%{transform:translate(-50%,-50%) scale(2.2);opacity:0;}'
    '100%{transform:translate(-50%,-50%) scale(0.6);opacity:0;}}'
    '.great-night-ring{'
    'pointer-events:none!important;'
    'overflow:visible!important;}'
    '</style>'
)

def _make_ring_div(color, shadow):
    return (
        '<div style="position:absolute;top:0;left:0;'
        'width:64px;height:64px;border-radius:50%;'
        f'border:3px solid {color};'
        f'box-shadow:0 0 14px {shadow};'
        'animation:great-night-pulse 1.8s ease-out infinite;'
        'pointer-events:none;"></div>'
    )

def _add_rings(locations, color, shadow, css_already_injected=False):
    """Render ring markers for a list of (lat,lon) or (name,coords,verdict) entries."""
    ring_div = _make_ring_div(color, shadow)
    for _i, entry in enumerate(locations):
        coords = entry[1] if isinstance(entry[0], str) else list(entry)
        _html = (_ring_css if (_i == 0 and not css_already_injected) else "") + ring_div
        folium.Marker(
            list(coords),
            icon=folium.DivIcon(
                html=_html,
                icon_size=(0, 0), icon_anchor=(0, 0),
                class_name="great-night-ring"),
        ).add_to(m)
    return True  # css injected

# ── GREAT NIGHT SCAN result — vòng tròn nhấp nháy quanh tất cả địa điểm ──────
# Kích thước cố định theo pixel (DivIcon) → không thay đổi khi zoom in/out.
_scan_r = st.session_state._scan_result
if _scan_r and _scan_r != "none":
    _is_best_ring    = st.session_state.get("_scan_best", False)
    _is_tonight_ring = st.session_state.get("_scan_tonight", False)

    if _is_tonight_ring:
        _top3_ring_tn = _scan_r.get("top3", None)
        if _top3_ring_tn:
            # top3 entries: (date, day_off, loc_name, loc_coords, verdict, moon_illum, is_weekend)
            _locs_tn = [(_tln3, _tlc3, None) for _, _, _tln3, _tlc3, *_ in _top3_ring_tn]
        else:
            _locs_tn = _scan_r.get("all_locs", [(_scan_r["loc_name"], _scan_r["loc_coords"], _scan_r["verdict"])])
        _add_rings(_locs_tn, "#fbcfe8", "rgba(251,207,232,0.85)")

    elif _is_best_ring:
        _top3_ring = _scan_r.get("top3", None)
        if _top3_ring:
            _locs_best = [(_tln3, _tlc3, None) for _, _, _tln3, _tlc3, *_ in _top3_ring]
        else:
            _locs_best = _scan_r.get("all_locs", [(_scan_r["loc_name"], _scan_r["loc_coords"], _scan_r["verdict"])])
        _add_rings(_locs_best, "#fbbf24", "rgba(251,191,36,0.85)")

    else:
        # Scan command: vẽ vòng tròn xanh cho tất cả địa điểm PERFECT NIGHT
        _all_locs = _scan_r.get("all_locs", [(_scan_r["loc_name"], _scan_r["loc_coords"], _scan_r["verdict"])])
        _add_rings(_all_locs, "#6ee7b7", "rgba(110,231,183,0.8)")

# ── AI CHAT result — vòng tròn nhấp nháy (xanh lơ) quanh các địa điểm AI vừa đề xuất ──
# (Vòng tròn AI nay do JS trong map vẽ qua cầu nối __astroSel → kết quả AI mới KHÔNG làm map dựng lại / nháy.)

# (ghim 📍 cho điểm tự do do JS trong map vẽ — xem _ASTRO_SEL_JS)

# ── MAP CLICK HANDLER ─────────────────────────────────────────────────────────
# Chạy trong on_change của map, tức là TRƯỚC khi script chạy lại → mỗi lần click chỉ chạy 1 lượt.
# (Trước đây: lượt 1 dựng lại cả map chỉ để đọc click rồi st.rerun() → lượt 2 dựng lại lần nữa.)
# "return" = đã cập nhật session_state xong.
def _handle_map_click(map_data):
    if not map_data:
        return
    clicked_tip = map_data.get("last_object_clicked_tooltip")
    lc          = map_data.get("last_clicked")

    # ── Priority 0: SCAN sentinel — generic region-based encoding ───────────────
    # lat=89.85 → best <region>     (lng = 100+region_idx)
    # lat=89.75 → tonight <region>  (lng = 100+region_idx)
    # lat=89.65 → "off": tắt banner/ring ngay lập tức, không load data
    # lat=89.35 → "<region> N" plain scan (lng = 300 + region_idx*10 + (N-1))  ← rewritten from scratch
    # region_idx: 0=hokkaido,1=tohoku,2=kanto,3=chubu,4=kansai,5=chugoku,6=shikoku,7=kyushu,8=okinawa,9=japan
    _REGION_BY_IDX = ["hokkaido", "tohoku", "kanto", "chubu", "kansai", "chugoku", "shikoku", "kyushu", "okinawa", "japan"]
    _lc_lat = lc.get("lat", 0) if lc else 0
    _lc_lng = lc.get("lng", 0) if lc else 0
    _is_best_trig    = abs(_lc_lat - 89.85) < 0.02
    _is_tonight_trig = abs(_lc_lat - 89.75) < 0.02
    _is_off_trig     = abs(_lc_lat - 89.65) < 0.02
    _is_mkw_scan_trig = abs(_lc_lat - 89.55) < 0.02
    _is_mkw_best_trig = abs(_lc_lat - 89.45) < 0.02
    _is_region_scan_trig = abs(_lc_lat - 89.35) < 0.02
    if lc and lc != st.session_state._last_lc and (
            _is_best_trig or _is_tonight_trig or _is_off_trig or
            _is_mkw_scan_trig or _is_mkw_best_trig or _is_region_scan_trig):
        st.session_state._ai_rings = []   # Search box scan/off → bỏ vòng tròn + bảng của AI
        st.session_state._ai_panel = []
    if _is_mkw_scan_trig and lc and lc != st.session_state._last_lc:
        _d = max(0, min(6, round((_lc_lng - 200.0) * 100)))
        st.session_state._last_lc = lc
        st.session_state._scan_days = _d
        st.session_state._scan_region = "__mkw__"
        st.session_state._scan_best = False
        st.session_state._scan_tonight = False
        st.session_state._scan_scanning = True
        return
    if _is_mkw_best_trig and lc and lc != st.session_state._last_lc:
        st.session_state._last_lc = lc
        st.session_state._scan_days = 0
        st.session_state._scan_region = "__mkw__"
        st.session_state._scan_best = True
        st.session_state._scan_tonight = False
        st.session_state._scan_scanning = True
        return
    if _is_off_trig and lc and lc != st.session_state._last_lc:
        # "off": tắt kết quả search ngay — không gọi _run_*_scan, không gọi API.
        st.session_state._last_lc       = lc
        st.session_state._scan_result   = None
        st.session_state._scan_fallback_label = None
        st.session_state._scan_scanning = False
        return
    if _is_region_scan_trig and lc and lc != st.session_state._last_lc:
        # lng = 300 + region_idx*10 + (N-1)  →  region_idx = (lng-300)//10, N-1 = (lng-300)%10
        _raw = int(round(_lc_lng - 300.0))
        _ridx2 = max(0, min(9, _raw // 10))
        _nminus1 = max(0, min(5, _raw % 10))
        st.session_state._last_lc = lc
        st.session_state._scan_days = _nminus1
        st.session_state._scan_region = _REGION_BY_IDX[_ridx2]
        st.session_state._scan_best = False
        st.session_state._scan_tonight = False
        st.session_state._scan_scanning = True
        return
    _is_any_scan = _is_best_trig or _is_tonight_trig
    _matched_region = None
    if _is_any_scan:
        _offset = _lc_lng - 100.0
        if -0.01 <= _offset <= 9.01:  # region_idx 0-9
            _ridx = int(round(_offset))
            if 0 <= _ridx <= 9:
                _matched_region = _REGION_BY_IDX[_ridx]
    if lc and lc != st.session_state._last_lc and _matched_region is not None:
        st.session_state._last_lc       = lc
        st.session_state._scan_days     = 0
        st.session_state._scan_region   = _matched_region
        st.session_state._scan_best     = _is_best_trig
        st.session_state._scan_tonight  = _is_tonight_trig
        st.session_state._scan_scanning = True
        return

    # ── Priority 1: star marker click (via tooltip) ───────────────────────────
    # last_clicked luôn NULL với DivIcon, chỉ dùng tooltip để detect click ngôi sao.
    # Tooltip HTML chỉ chứa _strip_loc_num(bname) → match theo tên stripped.
    # last_object_clicked_tooltip của st_folium là giá trị "dính" (vẫn còn sau khi đã click sao). Chỉ coi là click sao
    # khi tooltip KHÁC tooltip đã xử lý lần trước (_seen_tip); nếu không thì để click tự do bên dưới được xử lý.
    _tip_s = str(clicked_tip) if clicked_tip else ""
    if _tip_s and _tip_s != st.session_state.get("_seen_tip"):
        st.session_state._seen_tip = _tip_s
        matched = None
        tip_str = str(clicked_tip)
        for bname, bcoords in LOCATION_DATABASE.items():
            stripped = _strip_loc_num(bname)
            if stripped in tip_str:
                matched = (bname, bcoords)
                break
        if matched:
            bname, bcoords = matched
            _tip_key = f"{bcoords[0]:.4f},{bcoords[1]:.4f}"
            if _tip_key != st.session_state._last_tip:
                # Nếu click sao mới → xử lý và lưu key để chặn rerun kép
                # Nếu click lại cùng sao → _tip_key == _last_tip → skip (không cần rerun)
                st.session_state._last_tip       = _tip_key
                st.session_state._tip_click_id   = int(time.time() * 1000)
                st.session_state._last_lc        = lc
                st.session_state.lat             = bcoords[0]
                st.session_state.lon             = bcoords[1]
                st.session_state.location_name   = bname
                st.session_state.is_custom_point = False
                st.session_state._need_fly       = False
                st.session_state.day_offset      = 0
                st.session_state._skip_prefetch  = True
                st.session_state.sel_date        = date_options[0]
                return
        else:
            # Tooltip không match sao nào → reset để lần sau click cùng sao vẫn work
            st.session_state._last_tip = None

    # ── Priority 2: free-click on empty map ──────────────────────────────────
    if lc and lc != st.session_state._last_lc:
        st.session_state._last_lc = lc
        c_lat = round(lc["lat"], 4)
        c_lon = ((round(lc["lng"], 4) + 180) % 360) - 180
        hit = next(((n, c) for n, c in LOCATION_DATABASE.items()
                    if abs(c_lat - c[0]) < 0.03 and abs(c_lon - c[1]) < 0.03), None)
        if hit:
            bname, bcoords = hit
            if (abs(bcoords[0] - st.session_state.lat) > 0.0001 or
                    abs(bcoords[1] - st.session_state.lon) > 0.0001 or
                    st.session_state.is_custom_point):
                st.session_state._tip_click_id   = int(time.time() * 1000)
                st.session_state.lat             = bcoords[0]
                st.session_state.lon             = bcoords[1]
                st.session_state.location_name   = bname
                st.session_state.is_custom_point = False
                st.session_state._last_tip       = None
                st.session_state.day_offset      = 0
                st.session_state._skip_prefetch  = True
                st.session_state.sel_date        = date_options[0]
                return
        else:
            if abs(c_lat - st.session_state.lat) > 0.0001 or abs(c_lon - st.session_state.lon) > 0.0001:
                st.session_state.lat             = c_lat
                st.session_state.lon             = c_lon
                st.session_state.location_name   = fetch_location_name(c_lat, c_lon)
                st.session_state.is_custom_point = True
                st.session_state._last_tip       = None
                st.session_state.day_offset      = 0
                st.session_state._skip_prefetch  = True
                st.session_state.sel_date        = date_options[0]
                return

# ── DÙNG LẠI MAP ĐÃ DỰNG ─────────────────────────────────────────────────────
# st_folium() phải render lại toàn bộ marker mỗi lượt chạy (phần tốn thời gian nhất của trang), dù map không đổi.
# Lần đầu: gọi st_folium như cũ và ghi lại tham số gửi xuống trình duyệt.
# Các lượt sau, nếu "chữ ký" map không đổi: gửi lại đúng tham số đó, bỏ qua bước render.
try:
    import streamlit_folium as _stf2
    if not getattr(_stf2, "_astro_args_patched", False):
        _orig_cf = _stf2._component_func
        def _astro_component(*a, **kw):
            _res = _orig_cf(*a, **kw)
            try:
                st.session_state["_astro_map_args"] = (st.session_state.get("_astro_map_sig"), dict(kw))
            except Exception:
                pass
            return _res
        _stf2._astro_orig_component = _orig_cf
        _stf2._component_func = _astro_component
        _stf2._astro_args_patched = True
except Exception:
    _stf2 = None

def _on_map_change(hash_key):
    _handle_map_click(st.session_state.get(hash_key))

def _render_map(fmap, kwargs):
    import functools
    cached = st.session_state.get("_astro_map_args")
    orig = getattr(_stf2, "_astro_orig_component", None)
    if orig is not None and cached and cached[0] == st.session_state._astro_map_sig:
        args = dict(cached[1])
        args["center"] = kwargs.get("center")
        args["zoom"] = kwargs.get("zoom")
        args["on_change"] = functools.partial(_on_map_change, args["key"])
        orig(**args)
        return
    # Lần đầu hoặc map thay đổi: dựng đầy đủ. on_change của st_folium chép dữ liệu click vào session_state[key].
    st_folium(fmap, on_change=functools.partial(_on_map_change, kwargs["key"]), **kwargs)

# ── st_folium ─────────────────────────────────────────────────────────────────
# QUAN TRỌNG: KHÔNG đưa "zoom"/"center" vào returned_objects.
# Nếu có → mỗi pan/zoom map trả data về Python → Streamlit rerun → map refresh.
# Chỉ return những gì cần xử lý click. Zoom/center được lưu qua _need_fly flag.
# ── KHOÁ COMPONENT ỔN ĐỊNH: map chỉ bị tạo lại khi các đầu vào CẤU TRÚC của map đổi ───────────
# streamlit-folium dùng hash của toàn bộ JS làm key component → bất kỳ thay đổi JS nào (kể cả ngoài ý muốn)
# đều làm map reload. Ở đây hash chỉ gồm: tâm/zoom khởi tạo, tile, kết quả scan, vòng tròn AI.
# Chọn sao / đổi địa điểm KHÔNG nằm trong đó (đã được JS trong map tự xử lý qua cầu nối __astroSel).
st.session_state._astro_map_sig = repr((
    st.session_state.map_tile,
    repr(st.session_state.get("_scan_result")),
    st.session_state.get("_scan_best"), st.session_state.get("_scan_tonight"),
    (datetime.utcnow() + timedelta(hours=9)).strftime("%Y-%m-%d"),
))
try:
    import streamlit_folium as _stf
    if not getattr(_stf, "_astro_hash_patched", False):
        _orig_gjh = _stf.generate_js_hash
        def _astro_gjh(js_string, key=None, return_on_hover=False):
            _sig = st.session_state.get("_astro_map_sig")
            if _sig is not None and key == "astro_map_main":
                import hashlib as _hl
                return _hl.sha256((str(_sig) + str(key) + str(return_on_hover)).encode()).hexdigest()
            return _orig_gjh(js_string, key, return_on_hover)
        _stf.generate_js_hash = _astro_gjh
        _stf._astro_hash_patched = True
except Exception:
    pass
_map_key = "astro_map_main"
_stfolium_kwargs = dict(
    width='stretch', height=575, key=_map_key,
    returned_objects=["last_clicked", "last_object_clicked_tooltip"],
)
if st.session_state._need_fly:
    _stfolium_kwargs["center"] = st.session_state.map_center
    _fz = st.session_state.pop("_need_fly_zoom", None)
    if _fz:
        _stfolium_kwargs["zoom"] = _fz     # center/zoom đổi chỉ bay camera, KHÔNG dựng lại map
    st.session_state._need_fly = False   # reset ngay — chỉ fly 1 lần
_render_map(m, _stfolium_kwargs)
# (Chuyển xuống SAU map: AI chạy lâu, nếu đặt trước map thì map chưa kịp vẽ nên biến mất suốt lúc chờ.)
# --- LOGIC XỬ LÝ ---
_ai_j = _AI_JOBS_G.get(st.session_state.get("_ai_job_id"))
if _ai_j is not None and _ai_j["done"]:
    _AI_JOBS_G.pop(st.session_state._ai_job_id, None)
    st.session_state._ai_job_id = None
    answer, fly_to = _ai_j["answer"], _ai_j["fly"]
    st.session_state.astro_ai_answer = answer

    if fly_to:
        # Giống hệt pattern "Priority 1 (click sao)" / nút Scan: set đầy đủ
        # lat/lon/location_name/day_offset/sel_date + cờ _need_fly để bản đồ
        # THỰC SỰ bay tới đúng địa điểm và lịch (calendar) nhảy đúng đêm mà AI
        # vừa đề xuất là ưu tiên số 1. Trước đây chỉ set lat/lon/map_center/zoom
        # nên day_offset (lịch) không đổi, và thiếu _need_fly nên bản đồ có khi
        # không bay tới nơi mới.
        _ai_day_off = fly_to.get("day_off", 0)
        st.session_state.lat             = fly_to["lat"]
        st.session_state.lon             = fly_to["lon"]
        st.session_state.map_center      = [fly_to["lat"], fly_to["lon"]]
        st.session_state.zoom            = 9
        st.session_state._need_fly_zoom  = 9
        if fly_to.get("name"):
            st.session_state.location_name = fly_to["name"]
        st.session_state.is_custom_point = False
        st.session_state.day_offset      = _ai_day_off
        st.session_state.sel_date        = date_options[_ai_day_off]
        st.session_state._need_fly       = True
        st.session_state._last_tip       = None
        st.session_state._skip_prefetch  = True
    st.rerun()
if _ai_question and _ai_question.strip():
    user_query = _ai_question.strip()

    if user_query != st.session_state.get("astro_last_processed_query"):
        st.session_state.astro_last_processed_query = user_query
        st.session_state.astro_last_question = user_query

        # Placeholder của ô chat là "câu hỏi lần trước" và chỉ đổi sau khi script chạy xong → trong lúc AI đang xử lý
        # nó vẫn hiện câu cũ. Đổi ngay bằng JS (iframe 0px) để lúc load đã thấy câu mới.
        try:
            import json as _json_ph
            import streamlit.components.v1 as _ph_comp
            _ph_comp.html(
                "<script>(function(){try{var t=window.parent.document.querySelector("
                "'[data-testid=\"stChatInput\"] textarea');if(t)t.placeholder="
                + _json_ph.dumps(user_query, ensure_ascii=False).replace("</", "<\\/") + ";}catch(e){}})();</script>",
                height=0)
        except Exception:
            pass

        _ai_start_job(user_query)
        st.rerun()
# ------------------------------------------------------------------------------ (hết KHỐI C v7)

# ── TOP-CENTER MAP LABEL — NIGHT VERDICT: giữ chỗ ngay dưới map (điền nội dung sau khi có thời tiết) ──
_verdict_slot = st.empty()
# Slot rỗng không chiếm khoảng cách (gap) → bảng bên dưới bị kéo lên rồi đẩy xuống. Vì vậy lấp ngay bằng nhãn lần trước.
_VERDICT_BLANK = '<div style="height:0;"></div>'
_verdict_slot.markdown(st.session_state.get("_verdict_html", _VERDICT_BLANK), unsafe_allow_html=True)

# ── SCAN RESULT BANNER — overlay bottom-left của map ────────────────────────
# Dùng cùng cơ chế margin-top âm như top-center label (đã được xác nhận hoạt động).
# Map height=575. top-center dùng margin-top=-644, position:absolute;top:40px.
# Bottom-left: margin-top=-644 + position:absolute;top:505px (575-56px banner-14px padding)
# ── AI SUMMARY PANEL — bảng tóm tắt các địa điểm AI đề xuất (overlay góc dưới-trái bản đồ) ──
# Cùng cơ chế margin-top âm như banner Scan; neo đáy (translateY(-100%)) nên cao bao nhiêu cũng không tràn.
_ai_rows = st.session_state.get("_ai_panel") or []
if _ai_rows:
    import html as _aih
    _AI_TIER_CLR = {"PERFECT NIGHT": "#6ee7b7", "GOOD STARRY NIGHT": "#fcd34d"}
    _AI_RANK = ["🥇", "🥈", "🥉"]
    _ai_parts = []
    for _i, _r in enumerate(_ai_rows):
        _bits = []
        if _r.get("tier"):
            _bits.append(f'<span style="color:{_AI_TIER_CLR.get(_r["tier"], "#94a3b8")};font-weight:700;">'
                         f'{_aih.escape(str(_r["tier"]))}</span>')
        if _r.get("detail"):
            _bits.append(_aih.escape(str(_r["detail"])))
        if _r.get("moon") is not None:
            _bits.append(f'🌙 {float(_r["moon"]):.0f}%')
        if _r.get("bortle") is not None:
            try:
                _bits.append(f'Bortle {float(_r["bortle"]):.1f}')
            except (TypeError, ValueError):
                pass
        if _r.get("nk") is not None:
            _bits.append(f'Nippon Kishou {_r["nk"]}/4')
        _stars_html = (_half_star_html(_r["stars_val"]) if _r.get("stars_val") is not None
                       else _aih.escape(str(_r.get("stars", ""))))
        _bdr = "" if _i == len(_ai_rows) - 1 else "border-bottom:1px solid rgba(103,232,249,0.20);"
        _ai_parts.append(
            f'<div style="padding:5px 0;{_bdr}">'
            f'<div style="display:flex;align-items:center;gap:8px;">'
            f'<span style="font-size:15px;flex-shrink:0;">{_AI_RANK[_i] if _i < 3 else "▪"}</span>'
            f'<span class="ai-pick" data-idx="{_i}" title="Click to select this location" '
            f'style="cursor:pointer;pointer-events:auto;text-decoration:underline dotted rgba(165,243,252,.45);'
            f'text-underline-offset:3px;color:#a5f3fc;font-weight:700;font-size:13px;flex:1;overflow:hidden;'
            f'text-overflow:ellipsis;white-space:nowrap;">{_aih.escape(_r.get("name", ""))}'
            f'<span style="color:#64748b;font-weight:500;font-size:10px;"> {_aih.escape(_r.get("pref", ""))}</span></span>'
            f'<span style="color:{"#fcd34d" if _r.get("wk") else "#94a3b8"};font-size:11px;flex-shrink:0;">{_aih.escape(_r.get("date", ""))}</span>'
            f'<span style="font-size:14px;line-height:1;flex-shrink:0;white-space:nowrap;">{_stars_html}</span>'
            f'</div>'
            f'<div style="color:#94a3b8;font-size:10px;margin:2px 0 0 23px;line-height:1.35;">{" · ".join(_bits)}</div>'
            f'</div>')
    st.markdown(f"""
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9998;pointer-events:none;">
<style>
.ai-sum{{transform:translateY(-100%) scale(0.6667);max-width:calc((100% - 12px) * 1.5);}}
@media (min-width:768px) and (pointer:fine){{.ai-sum{{transform:translateY(-100%) scale(0.85);max-width:calc((100% - 12px) * 1.17);}}}}
</style>
<div class="ai-sum" style="
  position:absolute;top:calc(584px - var(--ms,0px));left:2px;transform-origin:left bottom;
  width:340px;
  background:rgba(4,22,32,0.12);border:1.5px solid rgba(103,232,249,0.80);
  border-radius:10px;padding:8px 12px;
  font-family:sans-serif;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);backdrop-filter:blur(3px);
  pointer-events:none;
">
<span class="mkw-x" data-close="ai" title="Close" style="position:absolute;top:3px;right:6px;pointer-events:auto;cursor:pointer;color:#cbd5e1;font-size:13px;line-height:1;font-family:sans-serif;padding:2px 4px;">✕</span>
<div style="color:#67e8f9;font-size:10px;font-weight:700;letter-spacing:0.5px;margin-bottom:4px;">
🤖 AI picks — summary
</div>
{"".join(_ai_parts)}
</div>
</div>""", unsafe_allow_html=True)

_scan_r2 = st.session_state._scan_result

if _scan_r2 and _scan_r2 != "none":
    _sr_date2   = _scan_r2["date"]
    _all_locs2  = _scan_r2.get("all_locs", [(_scan_r2["loc_name"], _scan_r2["loc_coords"], _scan_r2["verdict"])])
    _n_spots    = len(_all_locs2)
    _is_best_banner = st.session_state.get("_scan_best", False)
    _is_tonight_banner = st.session_state.get("_scan_tonight", False)
    _sr_tier    = _scan_r2["verdict"].get("tier", "PERFECT NIGHT")
    _top3       = _scan_r2.get("top3", None)

    if _is_tonight_banner and _top3:
        # ── Tonight banner: pink theme, top3 đêm nay ────────────────────────────
        _EN_WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        _rank_icons = ["🥇", "🥈", "🥉"]
        _rows_html_parts_tn = []
        _top3_len_tn = len(_top3)
        for _i, (_td, _tdoff, _tln, _tlc, _tv, _tmi, _tiw) in enumerate(_top3):
            _rank_icon = _rank_icons[_i] if _i < 3 else "▪"
            _short_name = _tln.split(",")[0].strip()
            _short_name = _short_name.split(".", 1)[-1].strip() if "." in _short_name else _short_name
            _streak = _tv.get("best_streak", 0)
            _stars = _tv.get("stars", "")
            _day_str = f"{_td.month}/{_td.day} {_EN_WD[_td.weekday()]}"
            _is_last_row_tn = (_i == _top3_len_tn - 1)
            _row_border_tn = "" if _is_last_row_tn else "border-bottom:1px solid rgba(251,207,232,0.22);"
            _rows_html_parts_tn.append(
                f'<div style="display:flex;align-items:center;gap:8px;padding:4px 0;{_row_border_tn}">'
                f'<span style="font-size:15px;flex-shrink:0;">{_rank_icon}</span>'
                f'<span style="color:#fbcfe8;font-weight:700;font-size:13px;flex:1;'
                f'overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{_short_name}</span>'
                f'<span style="color:#f9a8d4;font-size:11px;flex-shrink:0;">{_day_str}</span>'
                f'<span style="color:#f472b6;font-size:12px;flex-shrink:0;">{_stars}</span>'
                f'<span style="color:#fbcfe8;font-size:10px;flex-shrink:0;">{_streak}h</span>'
                f'</div>'
            )
        _moon_tn = _scan_r2["moon_illum"]
        _rows_joined_tn = "".join(_rows_html_parts_tn)
        _region_lbl_tn = _REGION_LABELS.get(_scan_r2.get("region", "kanto"), "Kanto")
        st.markdown(f"""
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9998;pointer-events:none;">
<div class="ai-sum" style="
  position:absolute;top:calc(584px - var(--ms,0px));left:2px;transform-origin:left bottom;
  width:320px;
  background:rgba(40,5,20,0.12);border:1.5px solid rgba(251,207,232,0.80);
  border-radius:10px;padding:8px 12px;
  font-family:sans-serif;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);backdrop-filter:blur(3px);
  pointer-events:none;
">
<span class="mkw-x" data-close="scan" title="Close" style="position:absolute;top:3px;right:6px;pointer-events:auto;cursor:pointer;color:#cbd5e1;font-size:13px;line-height:1;font-family:sans-serif;padding:2px 4px;">✕</span>
<div style="color:#fbcfe8;font-size:10px;font-weight:700;letter-spacing:0.5px;margin-bottom:6px;">
🌸 Tonight — best spots ({_region_lbl_tn}) / moon {_moon_tn:.0f}%
</div>
{_rows_joined_tn}
</div>
</div>""", unsafe_allow_html=True)
    elif _is_best_banner and _top3:
        # ── Best banner: hiện 3 địa điểm xếp hạng cao nhất ─────────────────────
        _EN_WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        _top3_dates_seen = set()
        _top3_dates_list = []
        for (_td, _tdoff, _tln, _tlc, _tv, _tmi, _tiw) in _top3:
            _dk = _td.strftime("%Y-%m-%d")
            if _dk not in _top3_dates_seen:
                _top3_dates_seen.add(_dk)
                _top3_dates_list.append(_td)
        if len(_top3_dates_list) == 1:
            _dh0 = _top3_dates_list[0]
            _date_header = f"Best locations this week ({_dh0.month}/{_dh0.day} {_EN_WD[_dh0.weekday()]})"
        else:
            _dparts = [f"{_dx.month}/{_dx.day} {_EN_WD[_dx.weekday()]}" for _dx in _top3_dates_list]
            _date_header = f"Best locations this week ({', '.join(_dparts)})"
        _region_lbl_best = "mkw" if _scan_r2.get("_is_mkw") else _REGION_LABELS.get(_scan_r2.get("region", "kanto"), "Kanto")
        _date_header = f"{_date_header} — {_region_lbl_best}"
        _rank_icons = ["🥇", "🥈", "🥉"]
        _rows_html_parts = []
        _top3_len = len(_top3)
        for _i, (_td, _tdoff, _tln, _tlc, _tv, _tmi, _tiw) in enumerate(_top3):
            _rank_icon = _rank_icons[_i] if _i < 3 else "▪"
            _short_name = _tln.split(",")[0].strip()
            _short_name = _short_name.split(".", 1)[-1].strip() if "." in _short_name else _short_name
            _streak = _tv.get("best_streak", 0)
            _stars = _tv.get("stars", "")
            _loc_color = "#fcd34d" if _tiw else "#e2e8f0"
            _day_str = f"{_td.month}/{_td.day} {_EN_WD[_td.weekday()]}"
            _is_last_row = (_i == _top3_len - 1)
            _row_border = "" if _is_last_row else "border-bottom:1px solid rgba(251,146,36,0.18);"
            _rows_html_parts.append(
                f'<div style="display:flex;align-items:center;gap:8px;padding:4px 0;{_row_border}">'
                f'<span style="font-size:15px;flex-shrink:0;">{_rank_icon}</span>'
                f'<span style="color:{_loc_color};font-weight:700;font-size:13px;flex:1;'
                f'overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{_short_name}</span>'
                f'<span style="color:#94a3b8;font-size:11px;flex-shrink:0;">{_day_str}</span>'
                f'<span style="color:#fbbf24;font-size:12px;flex-shrink:0;">{_stars}</span>'
                f'<span style="color:#6ee7b7;font-size:10px;flex-shrink:0;">{_streak}h</span>'
                f'</div>'
            )
        _rows_joined = "".join(_rows_html_parts)
        st.markdown(f"""
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9998;pointer-events:none;">
<div class="ai-sum" style="
  position:absolute;top:calc(584px - var(--ms,0px));left:2px;transform-origin:left bottom;
  width:320px;
  background:rgba(40,15,5,0.12);border:1.5px solid rgba(251,146,36,0.85);
  border-radius:10px;padding:8px 12px;
  font-family:sans-serif;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);backdrop-filter:blur(3px);
  pointer-events:none;
">
<span class="mkw-x" data-close="scan" title="Close" style="position:absolute;top:3px;right:6px;pointer-events:auto;cursor:pointer;color:#cbd5e1;font-size:13px;line-height:1;font-family:sans-serif;padding:2px 4px;">✕</span>
<div style="color:#fb923c;font-size:10px;font-weight:700;letter-spacing:0.5px;margin-bottom:6px;">
🏆 {_date_header}
</div>
{_rows_joined}
</div>
</div>""", unsafe_allow_html=True)
    else:
        # ── scan banner (không phải best) hoặc best không có top3 ──────────────
        if _is_best_banner:
            _ban_bg  = "rgba(40,15,5,0.14)"
            _ban_bdr = "rgba(251,146,36,0.85)"
            _ban_clr = "#fcd34d"
            _ban_loc = _scan_r2["loc_name"].split(",")[0].strip()
            _ban_loc = _ban_loc.split(".",1)[-1].strip() if "." in _ban_loc else _ban_loc
            _region_lbl_fb = _REGION_LABELS.get(_scan_r2.get("region", "kanto"), "Kanto")
            _ban_txt = f"{_sr_date2.month}/{_sr_date2.day} : {_sr_tier} · {_ban_loc} ({_region_lbl_fb}) / moon {_scan_r2['moon_illum']:.0f}%"
        else:
            _ban_bg  = "rgba(5,25,18,0.14)"
            _ban_bdr = "rgba(52,211,153,0.75)"
            _ban_clr = "#6ee7b7"
            _region_lbl_fb = _REGION_LABELS.get(_scan_r2.get("region", "kanto"), "Kanto")
            _ban_txt = f"{_sr_date2.month}/{_sr_date2.day} : PERFECT NIGHT ({_region_lbl_fb})   {_n_spots} spot{'s' if _n_spots > 1 else ''} / moon {_scan_r2['moon_illum']:.0f}%"
        st.markdown(f"""
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9998;pointer-events:none;">
<div class="ai-sum" style="
  position:absolute;top:calc(584px - var(--ms,0px));left:2px;transform-origin:left bottom;
  display:inline-flex;align-items:center;
  white-space:nowrap;width:fit-content;
  background:{_ban_bg};border:1.5px solid {_ban_bdr};
  border-radius:10px;padding:6px 28px 6px 13px;
  font-family:sans-serif;color:{_ban_clr};font-size:13px;font-weight:700;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);backdrop-filter:blur(3px);
  pointer-events:none;
">
<span class="mkw-x" data-close="scan" title="Close" style="position:absolute;top:3px;right:6px;pointer-events:auto;cursor:pointer;color:#cbd5e1;font-size:13px;line-height:1;font-family:sans-serif;padding:2px 4px;">✕</span>
{_ban_txt}
</div>
</div>""", unsafe_allow_html=True)

elif _scan_r2 == "none":
    _is_tonight_none = st.session_state.get("_scan_tonight", False)
    _is_best_none    = st.session_state.get("_scan_best", False)
    if _is_tonight_none:
        _range_lbl = "tonight"
    elif _is_best_none:
        _range_lbl = "next 7 days"
    else:
        _scan_days_lbl = st.session_state._scan_days
        _range_lbl = f"day {_scan_days_lbl}+" if _scan_days_lbl > 0 else "tonight+"
    _region_lbl_none = _REGION_LABELS.get(st.session_state.get("_scan_region", "kanto"), "Kanto")
    _fallback_lbl = st.session_state.get("_scan_fallback_label") or "unsettled weather"
    # ── Map fallback label → weather icons ──────────────────────────────────────
    def _fallback_icons(label):
        """Trả về 1-3 icon tương ứng với thời tiết trong fallback label."""
        _icons = []
        _lbl_lower = label.lower()
        if "snow" in _lbl_lower:
            _icons.append("❄️")
        if "rain" in _lbl_lower:
            _icons.append("🌧️")
        if "cloud" in _lbl_lower:
            _icons.append("☁️")
        if not _icons:
            if "clear" in _lbl_lower or "mostly clear" in _lbl_lower:
                _icons.append("🌟")
            elif "patchy" in _lbl_lower:
                _icons.append("🌤️")
            elif "bright" in _lbl_lower:
                _icons.append("🌃")
            else:
                _icons.append("🌥️")
        return " ".join(_icons)
    _fallback_icon_str = _fallback_icons(_fallback_lbl)
    st.markdown(f"""
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9998;pointer-events:none;">
<div class="ai-sum" style="
  position:absolute;top:calc(584px - var(--ms,0px));left:2px;transform-origin:left bottom;
  display:inline-flex;align-items:center;gap:5px;white-space:nowrap;width:fit-content;
  background:rgba(10,14,22,0.12);border:1.5px solid rgba(148,163,184,0.35);
  border-radius:10px;padding:6px 28px 6px 13px;
  font-family:sans-serif;color:#94a3b8;font-size:12px;font-weight:600;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);backdrop-filter:blur(3px);
  pointer-events:none;
">
<span class="mkw-x" data-close="scan" title="Close" style="position:absolute;top:3px;right:6px;pointer-events:auto;cursor:pointer;color:#cbd5e1;font-size:13px;line-height:1;font-family:sans-serif;padding:2px 4px;">✕</span>
<span style="font-size:15px;">{_fallback_icon_str}</span><span>{_fallback_lbl} in {_region_lbl_none} {_range_lbl}</span>
</div>
</div>""", unsafe_allow_html=True)

# ── Nút ✕ của các cửa sổ kết quả trên map (Search location / AI picks) ───────────────
# ✕ là phần tử HTML nằm trong cửa sổ (góc trên-phải); click được bắt bởi 1 listener nhỏ
# gắn vào trang cha, rồi bấm hộ nút Streamlit ẩn tương ứng → Python xoá kết quả + vòng tròn.
def _mkw_close_scan():
    st.session_state._scan_result = None
    st.session_state._scan_best = False
    st.session_state._scan_tonight = False
    st.session_state._scan_fallback_label = None
    st.session_state._scan_scanning = False

def _mkw_close_ai():
    st.session_state._ai_rings = []
    st.session_state._ai_panel = []

def _ai_pick_select(i):
    """Click tên địa điểm trong bảng AI picks → chọn địa điểm đó (sao nhấp nháy + bảng + map bay về giữa). Chạy trong callback → 1 lượt."""
    try:
        _ring = st.session_state._ai_rings[i]
        _row = st.session_state._ai_panel[i]
    except Exception:
        return
    _la, _lo = float(_ring[1]), float(_ring[2])
    _nm = next((n for n, c in LOCATION_DATABASE.items() if abs(c[0] - _la) < 0.001 and abs(c[1] - _lo) < 0.001), None) or _ring[0]
    _d = max(0, min(6, int(_row.get("day_off") or 0)))
    st.session_state.lat             = _la
    st.session_state.lon             = _lo
    st.session_state.map_center      = [_la, _lo]
    st.session_state.location_name   = _nm
    st.session_state.is_custom_point = False
    st.session_state.day_offset      = _d
    st.session_state.sel_date        = date_options[_d]
    st.session_state._need_fly       = True          # map bay về giữa (giữ nguyên zoom hiện tại)
    st.session_state._last_tip       = None
    st.session_state._tip_click_id   = int(time.time() * 1000)
    st.session_state._skip_prefetch  = True

st.markdown('<style>div[class*="st-key-mkw_close_"], div[class*="st-key-ai_pick_"]{display:none !important;}</style>', unsafe_allow_html=True)
if st.session_state._scan_result is not None:
    st.button("x", key="mkw_close_scan", on_click=_mkw_close_scan)
if st.session_state.get("_ai_panel"):
    st.button("x", key="mkw_close_ai", on_click=_mkw_close_ai)
    for _pi in range(len(st.session_state.get("_ai_panel") or [])):
        st.button("x", key=f"ai_pick_{_pi}", on_click=_ai_pick_select, args=(_pi,))
if st.session_state.get("astro_ai_answer"):
    st.button("x", key="mkw_close_chat", on_click=_astro_ai_close)
import streamlit.components.v1 as _mkw_comp
_mkw_comp.html("""<script>
(function(){try{
  var P = window.parent, D = P.document;
  if (P.__mkwXh) D.removeEventListener('click', P.__mkwXh, true);   // bản cũ (nếu có) bị thay bằng bản mới
  var h = function(e){
    var x = e.target, n = 0;
    while (x && n < 3) {
      var isX = (x.classList && x.classList.contains('mkw-x')) ||
        (x.children && x.children.length === 0 && (x.textContent || '').trim() === '✕' &&
         P.getComputedStyle(x).pointerEvents === 'auto' && !(x.closest && x.closest('button')));
      if (isX) break;
      x = x.parentElement; n++;
    }
    if (!x || n >= 3) return;
    var k;
    if (x.closest('[class*="st-key-astro_ai_answer_box"]')) k = 'chat';
    else { var w = x.parentElement; k = (w && (w.textContent || '').indexOf('AI picks') >= 0) ? 'ai' : 'scan'; }
    var b = D.querySelector('.st-key-mkw_close_' + k + ' button');
    console.log('[mkw] close', k, !!b);
    if (b) { e.preventDefault(); e.stopPropagation(); b.click(); }
  };
  P.__mkwXh = h; D.addEventListener('click', h, true);
  // Click tên địa điểm trong bảng AI picks → bấm nút Streamlit ẩn tương ứng
  if (P.__aiPickH) D.removeEventListener('click', P.__aiPickH, true);
  var hp = function(e){
    var t = e.target && e.target.closest ? e.target.closest('.ai-pick') : null;
    if (!t) return;
    var b = D.querySelector('.st-key-ai_pick_' + t.getAttribute('data-idx') + ' button');
    if (b) { e.preventDefault(); e.stopPropagation(); b.click(); }
  };
  P.__aiPickH = hp; D.addEventListener('click', hp, true);
}catch(err){ console.log('[mkw] bridge error', err); }})();
(function(){try{
  var P = window.parent, D = P.document;
  try { if (P.__ncObs) { P.__ncObs.disconnect(); } } catch (e0) {}
  var TOKEN = String(Date.now()) + '-' + Math.random().toString(36).slice(2);
  var ICON = '<svg viewBox="0 0 24 24"><path d="M5 3h8.5l-2 2H5v14h14v-6.5l2-2V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm14.6.4 1.9 1.9a1 1 0 0 1 0 1.4L12 15.2 9 16l.8-3L18.2 3.4a1 1 0 0 1 1.4 0z"/></svg>';
  function hideOrig() {
    var kb = D.querySelector('.st-key-astro_newchat_btn');
    if (!kb) return;
    var x = kb;
    while (x.parentElement && x.parentElement.children.length === 1) { x = x.parentElement; }
    x.style.setProperty('display', 'none', 'important');
  }
  function ensure() {
    hideOrig();
    var ci = D.querySelector('[data-testid="stChatInput"]');
    if (!ci) return;
    var ta = ci.querySelector('textarea');
    if (ta && ta.__asTok !== TOKEN) {
      ta.__asTok = TOKEN;
      var busy = false;
      var fit = function() {
        if (busy) return; busy = true;
        if (!ta.value) { ta.style.removeProperty('height'); }
        else {
          ta.style.setProperty('height', 'auto', 'important');
          ta.style.setProperty('height', Math.min(ta.scrollHeight, 126) + 'px', 'important');
        }
        setTimeout(function() { busy = false; }, 0);
      };
      ta.addEventListener('input', function() { fit(); setTimeout(fit, 30); });
      ta.addEventListener('focus', fit);
      // Streamlit tự đặt lại style.height khi gõ → áp lại chiều cao theo nội dung
      new MutationObserver(function() { if (ta.value && ta.style.getPropertyPriority('height') !== 'important') fit(); })
        .observe(ta, {attributes: true, attributeFilter: ['style']});
    }
    // Iframe chứa script này có thể bị Streamlit dựng lại sau mỗi lần hỏi AI: nút cũ vẫn nằm trong trang nhưng handler của nó
    // thuộc iframe đã huỷ nên bấm không có tác dụng. Mỗi bản script có TOKEN riêng → thấy nút của bản cũ thì xoá và tạo lại.
    var ex = ci.querySelector('.nc-btn');
    if (ex && ex.getAttribute('data-nc-token') === TOKEN) return;
    if (ex) ex.remove();
    var send = ci.querySelector('button');
    if (!send || !send.parentNode) return;
    var b = D.createElement('button');
    b.type = 'button'; b.className = 'nc-btn'; b.title = 'New chat'; b.innerHTML = ICON;
    b.setAttribute('data-nc-token', TOKEN);
    b.addEventListener('click', function(e) {
      e.preventDefault(); e.stopPropagation();
      var t = D.querySelector('.st-key-astro_newchat_btn button');
      if (t) t.click();
    });
    send.parentNode.insertBefore(b, send);
  }
  ensure();
  var o = new P.MutationObserver(ensure);
  o.observe(D.body, { childList: true, subtree: true });
  P.__ncObs = o;
}catch(err){ console.log('[nc] error', err); }})();
</script>""", height=0)

# ── CẦU NỐI chọn địa điểm → JS trong map (không đổi HTML của map nên map không reload) ──
_sel_key = next((f"{c[0]:.4f},{c[1]:.4f}" for c in LOCATION_DATABASE.values()
                 if abs(c[0]-st.session_state.lat) < 0.001 and abs(c[1]-st.session_state.lon) < 0.001), "")
import json as _json_sel
_sel_payload = _json_sel.dumps({
    "lat": round(float(st.session_state.lat), 5), "lon": round(float(st.session_state.lon), 5),
    "k": _sel_key, "name": _map_label_name(str(st.session_state.location_name)),
    "tok": st.session_state.get("_tip_click_id", 0), "sec": _TIP_SECONDS,
    "rings": [[round(float(_r[1]), 5), round(float(_r[2]), 5)] for _r in (st.session_state.get("_ai_rings") or [])],
}, ensure_ascii=False).replace("</", "<\\/")
_mkw_comp.html("<script>(function(){try{var P=window.parent;P.__astroSel=" + _sel_payload
               + ";P.dispatchEvent(new P.CustomEvent('astro-sel'));}catch(e){}})();</script>", height=0)

# ── LPM EXTERNAL LINK ─────────────────────────────────────────────────────────
# URL is used inline in the nav row beside the location selectbox
_lpm_url = (f"https://lightpollutionmap.app/"
            f"?lat={st.session_state.lat:.4f}&lng={st.session_state.lon:.4f}&zoom=10")

# ── TẢI THỜI TIẾT + BẢNG KẾT QUẢ: chạy SAU khi map đã vẽ xong (hiển thị từng phần) ──────────
# Trước đây đoạn này nằm phía trên map nên map phải chờ API thời tiết (5-10s). Nay map hiện trước,
# rồi mới tới nhãn Night verdict → bảng/biểu đồ bên dưới. Các hàm (def) vẫn nằm ở vị trí cũ.
hourly_data, _, _loc_utc_offset, _ep_label, _last_error = fetch_weather_7days(
    st.session_state.lat, st.session_state.lon, st.session_state.weather_source
)
try:
    _sm_sel = _wx_tonight_summary(hourly_data, _loc_utc_offset)
    if _sm_sel:
        _wx_sum_store()[f"{float(st.session_state.lat):.4f},{float(st.session_state.lon):.4f}"] = _sm_sel
except Exception:
    pass

# ── AUTO-DETECT JMA COVERAGE cho ngày được chọn ───────────────────────────────
# JMA MSM chỉ có ~3-4 ngày. Nếu user chọn JMA nhưng ngày đó JMA toàn null
# → tự động dùng ECMWF thay thế (prefer_jma=False) mà không cần user đổi tay.
def _jma_has_data_for_date(hourly, date_prefix):
    """Trả về True nếu JMA có ít nhất 1 giá trị không-None cho ngày date_prefix."""
    times = hourly.get("time", [])
    cc_jma = hourly.get("cloud_cover_jma_msm", [])
    for i, t in enumerate(times):
        if t.startswith(date_prefix) and i < len(cc_jma) and cc_jma[i] is not None:
            return True
    return False

# Auto-switch: chỉ can thiệp khi đang dùng JMA đơn lẻ, không đụng Blend
if st.session_state._source_auto and hourly_data:
    _cur = st.session_state.weather_source
    if _cur not in ("🔀 Blend (JMA&ECMWF)", "EU (ECMWF)"):
        jma_ok = (_jma_has_data_for_date(hourly_data, target_date.strftime("%Y-%m-%d")) or
                  _jma_has_data_for_date(hourly_data, next_date.strftime("%Y-%m-%d")))
        if not jma_ok:
            st.session_state.weather_source = "EU (ECMWF)"

# Sau auto-switch, cập nhật lại flags theo source hiện tại
prefer_jma = (st.session_state.weather_source != "EU (ECMWF)")
use_blend  = (st.session_state.weather_source == "🔀 Blend (JMA&ECMWF)")
use_ecmwf  = (st.session_state.weather_source == "EU (ECMWF)")

# UTC offset của location hiện tại (tính bằng giây) — dùng cho moon altitude
loc_utc_offset_h = _loc_utc_offset / 3600.0  # đổi sang giờ, ví dụ JST=+9, CST=-6

# Chuyển hourly_data sang dạng hashable để cache key hoạt động
_hourly_night = _merge_past_hours(hourly_data, st.session_state.lat, st.session_state.lon)
_hourly_frozen = tuple(
    (k, tuple(v) if isinstance(v, list) else v)
    for k, v in (_hourly_night.items() if _hourly_night else [])
)

# Prefetch các ngày KHÁC: skip hoàn toàn ngay sau khi đổi location,
# lần rerun tiếp theo mới prefetch theo thứ tự ngày liền kề trước.
if st.session_state._skip_prefetch:
    st.session_state._skip_prefetch = False
else:
    _day_off = st.session_state.day_offset
    _prio = []
    if _day_off + 1 < 7: _prio.append(_day_off + 1)
    if _day_off - 1 >= 0: _prio.append(_day_off - 1)
    for _p in range(7):
        if _p not in _prio and _p != _day_off:
            _prio.append(_p)
    for _poff in _prio:
        try:
            _build_night_data(
                st.session_state.lat, st.session_state.lon,
                _make_slots_for_offset(_night_base_jst, _poff),
                _hourly_frozen,
                st.session_state.weather_source,
                loc_utc_offset_h,
            )
        except Exception:
            pass

(weather_table_data, hours_labels, moon_altitudes, sun_altitudes,
 milkyway_altitudes, current_cloud_debug, sources_used) = _build_night_data(
    st.session_state.lat, st.session_state.lon,
    tuple(desired_slots),
    _hourly_frozen,
    st.session_state.weather_source,
    loc_utc_offset_h,
)
sources_used = set(sources_used)  # trả về từ cache là frozenset hoặc set, đảm bảo là set

# Label thực tế đã dùng — phân biệt auto-fallback với user chọn tay
if use_blend:
    active_source_label = ("🔀 Nippon Kishou & JMA&ECMWF" if st.session_state.day_offset < 3
                           else "🔀 JMA&ECMWF")
elif "ECMWF" in sources_used and "JMA" in sources_used:
    active_source_label = "JMA + EU (ECMWF)"
elif "ECMWF" in sources_used and prefer_jma:
    # User chọn JMA nhưng JMA không có data → auto-fallback sang ECMWF
    active_source_label = "EU (ECMWF IFS025) [auto-fallback]"
elif "ECMWF" in sources_used:
    active_source_label = "EU (ECMWF IFS025)"
elif "JMA" in sources_used:
    active_source_label = "JMA"
else:
    active_source_label = st.session_state.weather_source


# ── Nhãn NIGHT VERDICT trên map: nội dung được điền ở đoạn tải thời tiết phía dưới ──
# ── TOP-CENTER MAP LABEL — NIGHT VERDICT (full night 18:00~06:00) ────────────
if st.session_state.day_offset == 0:
    (_full_table_data, _full_hours_labels, _full_moon_alt, _full_sun_alt, *_rest_full) = _build_night_data(
        st.session_state.lat, st.session_state.lon,
        tuple(_full_night_slots),
        _hourly_frozen,
        st.session_state.weather_source,
        loc_utc_offset_h,
    )
    _verdict = _build_night_verdict(_full_table_data, _full_sun_alt, moon_pct)
else:
    _verdict = _build_night_verdict(weather_table_data, sun_altitudes, moon_pct)
if _verdict:
    # ── Tính nhiệt độ min/max của đêm (18:00~06:00) ──────────────────────────
    if st.session_state.day_offset == 0:
        _temp_src_table = _full_table_data
    else:
        _temp_src_table = weather_table_data
    _night_temps = [r.get("_temp") for r in _temp_src_table[:12] if r.get("_temp") is not None]
    if _night_temps:
        _temp_range_str = f"{round(max(_night_temps))}°-{round(min(_night_temps))}°"
    else:
        _temp_range_str = ""

    # ── Date label: "Tonight" nếu day_offset=0, còn lại "MM/DD night(min°~max°)" ─
    if st.session_state.day_offset == 0:
        _date_label = f"Tonight{f' ({_temp_range_str})' if _temp_range_str else ''}"
    else:
        _date_label = f"{target_date.month}月{target_date.day}日夜{f'({_temp_range_str})' if _temp_range_str else ''}"

    import re as _re_v
    _ver_bg = _re_v.sub(r"rgba\(([^)]*),\s*[0-9.]+\)", r"rgba(\1,0.10)", str(_verdict["bg"]))
    _warn_speed = "1.1s" if _verdict["anim"] == "blink-warn" else "1.9s"
    _html_label = f"""
<style>
@keyframes blink-warn   {{0%,100%{{opacity:1}}50%{{opacity:0.25}}}}
@keyframes blink-smile  {{0%,100%{{opacity:1;transform:scale(1)}}50%{{opacity:0.80;transform:scale(1.05)}}}}
@keyframes blink-neutral{{0%,100%{{opacity:1}}50%{{opacity:0.55}}}}
.astro-maplabel{{
  position:absolute;top:40px;left:50%;transform:translateX(-50%);
  z-index:9999;pointer-events:none;
  display:inline-flex;flex-direction:column;align-items:center;gap:1px;
  padding:5px 18px 6px 14px;border-radius:22px;
  font-family:sans-serif;
  white-space:nowrap;
  box-shadow:0 2px 16px rgba(0,0,0,0.75);
  backdrop-filter:blur(3px);
  background:{_ver_bg};border:1.5px solid {_verdict["border"]};color:{_verdict["color"]};
}}
body.astro-typing .astro-maplabel{{ opacity:0 !important;visibility:hidden; }}
.js-plotly-plot, .js-plotly-plot .svg-container, .js-plotly-plot .main-svg, .js-plotly-plot .draglayer, .js-plotly-plot .nsewdrag {{ touch-action: pan-y !important; }}
.astro-maplabel-top{{ font-size:9px;opacity:0.55;font-weight:600;letter-spacing:0.04em;line-height:1.2; }}
.astro-maplabel-main{{ display:flex;align-items:center;gap:7px;font-size:13px;font-weight:700;line-height:1.3; }}
.astro-maplabel-stars{{ font-size:11px;opacity:0.85;letter-spacing:1px; }}
@media (max-width:640px){{
  .astro-maplabel{{ padding:2px 10px 3px 9px;border-radius:14px; }}
  .astro-maplabel-top{{ font-size:8px;line-height:1.1; }}
  .astro-maplabel-main{{ gap:5px;font-size:11px;line-height:1.2; }}
  .astro-maplabel-main > span:first-child{{ font-size:12px !important; }}
  .astro-maplabel-stars{{ font-size:9px;letter-spacing:0; }}
}}
</style>
<div style="position:relative;margin-top:calc(-644px + var(--ms,0px));height:0;overflow:visible;z-index:9999;">
<div class="astro-maplabel">
  <span class="astro-maplabel-top">{_date_label}</span>
  <div class="astro-maplabel-main">
    <span style="animation:{_verdict["anim"]} {_warn_speed} ease-in-out infinite;display:inline-block;font-size:17px;">{_verdict["icon"]}</span>
    <span>{_verdict["tier"]}</span>
    <span class="astro-maplabel-stars">{_verdict["stars"]}</span>
  </div>
</div>
</div>"""
    st.session_state._verdict_html = _html_label
    _verdict_slot.markdown(_html_label, unsafe_allow_html=True)
else:
    st.session_state._verdict_html = _VERDICT_BLANK
    _verdict_slot.markdown(_VERDICT_BLANK, unsafe_allow_html=True)


# ── SKY QUALITY (Transparency/Seeing/Dew Risk) — tính trước khi vào layout ───
def _build_sky_quality(table_data, sun_alts=None):
    """Tính Transparency%, Seeing% và Dew Risk% trung bình cho khung tối thiên văn của đêm.

    - Transparency: dựa trên cloud cover (hệ số cao) + humidity (hệ số nhẹ, ẩm cao/khói
      mù làm mờ ảnh). 100% = trời trong hoàn toàn, khô.
    - Seeing: ước lượng từ wind speed (gió mạnh ở mặt đất → nhiễu động khí quyển cao),
      NHƯNG chỉ có ý nghĩa khi trời quang — nếu mây dày, seeing cũng bị giảm theo
      (không thể "thấy rõ" qua lớp mây). 100% = khí quyển ổn định VÀ trời trong.
    - Dew Risk: humidity càng cao → nguy cơ đọng sương trên ống kính càng cao.
      100% = nguy cơ rất cao (cần dây sưởi kính), 0% = không lo sương.

    Lưu ý: Humidity (độ ẩm tương đối, %) khác Dew Point (điểm sương, °C).
    Ở đây dùng Humidity làm proxy cho Dew Risk vì không có dữ liệu dew point riêng."""
    if not table_data:
        return None
    if len(table_data) > 12:
        table_data = table_data[:-1]
        if sun_alts is not None:
            sun_alts = sun_alts[:-1]
    if sun_alts is None:
        sun_alts = [-90] * len(table_data)

    transp_vals = []
    seeing_vals = []
    dew_vals = []
    for r, sa in zip(table_data, sun_alts):
        if sa is not None and sa > -12:
            continue
        cloud_str = r.get("☁️", "100%")
        humid_str = r.get("💧", "0%")
        wind_str  = r.get("💨", "0m/s")
        cloud_pct = int(cloud_str.replace("%","")) if cloud_str.replace("%","").isdigit() else 100
        humid_pct = int(humid_str.replace("%","")) if humid_str.replace("%","").isdigit() else 0
        try:
            wind_ms = float(wind_str.replace("m/s",""))
        except ValueError:
            wind_ms = 0.0

        # Transparency: trừ điểm theo cloud cover (hệ số cao) và humidity (hệ số nhẹ)
        transp = 100 - cloud_pct * 0.9 - max(0, humid_pct - 60) * 0.5
        transp_vals.append(max(0, min(100, transp)))

        # Seeing: gió nhẹ → ổn định khí quyển tốt. Gió > 2m/s → nhiễu động tăng.
        # Nhân thêm hệ số theo cloud cover — mây dày thì seeing không còn ý nghĩa.
        seeing_atmos = 100 - max(0, wind_ms - 2) * 9
        seeing_atmos = max(0, min(100, seeing_atmos))
        cloud_factor = max(0, 100 - cloud_pct) / 100  # 1.0 nếu trời quang, 0 nếu mây kín
        seeing = seeing_atmos * cloud_factor
        seeing_vals.append(max(0, min(100, seeing)))

        # Dew Risk: humidity ≥ 70% bắt đầu có nguy cơ, ≥ 95% → nguy cơ rất cao
        dew_risk = max(0, (humid_pct - 70)) * (100 / 30)  # 70%→0, 100%→100
        dew_vals.append(max(0, min(100, dew_risk)))

    if not transp_vals:
        return None
    avg_transp = round(sum(transp_vals) / len(transp_vals))
    avg_seeing = round(sum(seeing_vals) / len(seeing_vals))
    avg_dew    = round(sum(dew_vals) / len(dew_vals))
    return {"transparency": avg_transp, "seeing": avg_seeing, "dew_risk": avg_dew}

if st.session_state.day_offset == 0:
    _sky_q = _build_sky_quality(_full_table_data, _full_sun_alt)
else:
    _sky_q = _build_sky_quality(weather_table_data, sun_altitudes)

def _quality_color(val):
    if val >= 75: return "#6ee7b7"   # xanh lá — tốt
    elif val >= 45: return "#fde68a" # vàng — trung bình
    else: return "#fca5a5"           # đỏ — kém

def _quality_label(val):
    if val >= 75: return "Excellent"
    elif val >= 45: return "Average"
    else: return "Poor"

def _risk_color(val):
    """Cho các chỉ số mà cao = xấu (ví dụ Dew Risk)."""
    if val >= 60: return "#fca5a5"   # đỏ — nguy cơ cao
    elif val >= 25: return "#fde68a" # vàng — trung bình
    else: return "#6ee7b7"           # xanh lá — an toàn

def _risk_label(val):
    if val >= 60: return "High"
    elif val >= 25: return "Moderate"
    else: return "Low"

# ── LAYOUT: LEFT PANEL + RIGHT PANEL ─────────────────────────────────────────
st.markdown("""
    <style>
        /* Ép bảng chiếm toàn bộ chiều rộng nhưng cột 2 (Mây) chỉ chiếm 10% */
        [data-testid="stTable"] table { width: 100% !important; table-layout: fixed; }
        [data-testid="stTable"] td:nth-child(2), [data-testid="stTable"] th:nth-child(2) { width: 10% !important; }
        /* Đảm bảo cột 📸 Đánh giá có đủ chỗ hiển thị sao */
        [data-testid="stTable"] td:nth-child(5), [data-testid="stTable"] th:nth-child(5) { width: 35% !important; }
    </style>
""", unsafe_allow_html=True)
# ── TEMPERATURE hiện tại (Open-Meteo "current": cập nhật mỗi 15 phút, cả ngày lẫn đêm) ────────────────────
def _wx_icon(code, is_day=1):
    """Mã thời tiết WMO (Open-Meteo weather_code) → emoji (ngày/đêm)."""
    try:
        c = int(code)
    except (TypeError, ValueError):
        return ""
    day = bool(is_day)
    if c == 0:                      return "☀️" if day else "🌙"
    if c == 1:                      return "🌤️" if day else "🌙"
    if c == 2:                      return "⛅" if day else "☁️"
    if c == 3:                      return "☁️"
    if c in (45, 48):               return "🌫️"
    if c in (51, 53, 55, 56, 57):   return "🌦️" if day else "🌧️"
    if c in (61, 63, 65, 66, 67):   return "🌧️"
    if c in (71, 73, 75, 77):       return "❄️"
    if c in (80, 81, 82):           return "🌦️" if day else "🌧️"
    if c in (85, 86):               return "🌨️"
    if c in (95, 96, 99):           return "⛈️"
    return "🌡️"

_sky_temp_fragment = st.fragment(run_every="10m") if hasattr(st, "fragment") else (lambda f: f)

@_sky_temp_fragment
def _sky_temp_card(lat3, lon3, left_html):
    """Khung: [SKY QUALITY | TEMPERATURE]. Chạy lại mỗi 10 phút (không tải lại cả trang)."""
    _fb_note = ""
    try:
        try:
            d = _current_temp(lat3, lon3)
            _TEMP_LAST[(lat3, lon3)] = d
        except Exception:
            d = _TEMP_LAST.get((lat3, lon3))            # 1) lần đọc thành công gần nhất
            if d is not None:
                _fb_note = ""
            else:
              try:                                       # 2) dữ liệu dự báo theo giờ của điểm đang chọn (đã tải sẵn) + công thức Feels like (Steadman)
                _tms = hourly_data.get("time") or []
                _now_l = datetime.utcnow() + timedelta(seconds=_loc_utc_offset)
                _ix = _tms.index(_now_l.strftime("%Y-%m-%dT%H:00"))
                _t0 = float(get_val_blended(hourly_data, "temperature_2m", _ix, 1.0)[0])
                _ws = float(get_val_blended(hourly_data, "wind_speed_10m", _ix, 2.0)[0])
                _rh = float(get_val_blended(hourly_data, "relative_humidity_2m", _ix, 10.0)[0])
                _e = _rh / 100.0 * 6.105 * math.exp(17.27 * _t0 / (237.7 + _t0))
                d = {"t": _t0, "feels": _t0 + 0.33 * _e - 0.70 * _ws - 4.00, "time": _now_l.strftime("%Y-%m-%dT%H:00"),
                     "code": None, "day": 0}
              except Exception:
                d = None
              if d is None:                              # 3) số ước tính từ dữ liệu tóm tắt đã tải cho menu
                _sm = None
                for _k, _v in list(_wx_sum_store().items()):     # khoá lưu theo toạ độ gốc: tìm điểm gần nhất (<0.01°)
                    try:
                        _la, _lo = _k.split(",")
                        if abs(float(_la) - lat3) < 0.01 and abs(float(_lo) - lon3) < 0.01:
                            _sm = _v; break
                    except Exception:
                        pass
                if not _sm:
                    raise
                _cd = {"clear": 0, "partly": 2, "cloudy": 3, "rain": 61, "snow": 71}.get(_sm[2])
                d = {"t": float(_sm[0]), "feels": None, "time": "", "code": _cd, "day": 0}
                _fb_note = ""
        _tv = d["t"]
        _icon = _wx_icon(d.get("code"), d.get("day", 1)) if d.get("code") is not None else ""
        _col = "#93c5fd" if _tv < 5 else ("#fbbf24" if _tv < 25 else "#fb923c")
        _feels = f"Feels like {round(float(d['feels']))}° · " if d.get("feels") is not None else ""
        _hhmm = d["time"][11:16] if len(d["time"]) >= 16 else ""
        _big = f'{_tv:.1f}°C'
        if _tv <= 0:   # dưới 0°C: số nhấp nháy — 0°C chậm (2.4 s), càng lạnh càng nhanh, từ −20°C trở xuống nhanh nhất (0.35 s)
            _dur = max(0.35, 2.4 + _tv * (2.05 / 20.0))
            _blink = f"animation:tempblink {_dur:.2f}s ease-in-out infinite;"
        else:
            _blink = ""
        _small = f'{_feels}{_hhmm}{_fb_note}'
    except Exception as _e_tmp:
        _col, _big, _icon, _blink = "#64748b", "--", "", ""
        _small = f"unavailable ({type(_e_tmp).__name__}: {str(_e_tmp)[:60]})"
    _bl = "border-left:1px solid #334155;padding-left:10px;" if left_html else ""
    st.markdown(f"""
        <style>@keyframes tempblink {{0%,100%{{opacity:1;text-shadow:0 0 6px #facc15,0 0 14px rgba(250,204,21,.85),0 0 26px rgba(250,204,21,.5)}}50%{{opacity:.35;text-shadow:0 0 2px rgba(250,204,21,.3)}}}}</style>
        <div class="metric-card">
            <div style="display:flex;gap:10px;">
                {left_html}
                <div style="flex:1;min-width:0;{_bl}">
                    <span style="color:#94a3b8;font-size:12px;font-weight:bold;white-space:nowrap;">🌡️ TEMPERATURE NOW</span>
                    <div style="display:flex;align-items:center;gap:6px;margin-top:5px;line-height:1.2;">
                        <span style="font-size:28px;">{_icon}</span>
                        <span style="font-size:28px;font-weight:bold;color:{_col};{_blink}">{_big}</span>
                    </div>
                    <div style="font-size:12px;color:#94a3b8;margin-top:3px;">{_small}</div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

col_left, col_right = st.columns([2.5, 1.1])

with col_right:
    # Bortle — model chỉ chính xác trong lãnh thổ Nhật Bản, ẩn nếu ở ngoài (khi đó khung chỉ còn TEMPERATURE)
    _in_japan = (24.0 <= st.session_state.lat <= 46.0 and 122.0 <= st.session_state.lon <= 154.0)
    _sq_left = (
        f'''<div style="flex:1;min-width:0;">
                <span style="color:#94a3b8;font-size:13px;font-weight:bold;">🌌 SKY QUALITY</span>
                <div style="font-size:20px;font-weight:bold;color:#38bdf8;margin-top:5px;line-height:1.2;">Bortle Class {bortle_class:.1f}</div>
                <div style="font-size:12px;color:#e2e8f0;margin-top:3px;">SQM: <b>{sqm_val}</b> mag/arcsec²</div>
                <div style="font-size:10px;color:#94a3b8;margin-top:1px;">(World Atlas data)</div>
            </div>''' if _in_japan else "")
    _sky_temp_card(round(float(st.session_state.lat), 3), round(float(st.session_state.lon), 3), _sq_left)

    # Moon Phase + Coordinate — 1 block, trái/phải
    with (st.container(key="moon_wrap") if _moon_dlg else _ctxlib.nullcontext()):
      st.markdown(f"""
    <div class="metric-card">
        <div style="display:flex;gap:10px;">
            <div style="flex:1;">
                <span style="color:#94a3b8;font-size:13px;font-weight:bold;text-decoration:underline dotted rgba(148,163,184,.55);text-decoration-thickness:1px;text-underline-offset:4px;cursor:pointer;" title="Open moon calendar">🌙 MOON PHASE</span>
                <div style="display:flex;align-items:center;gap:8px;margin-top:5px;">
                    <img class="moonpct-img" src="data:image/svg+xml;base64,{_moon_img_b64(target_date)}" width="42" height="42" alt="moon" style="display:block;flex-shrink:0;">
                    <span class="moonpct-val" style="font-size:28px;font-weight:bold;color:#fbbf24;">{moon_pct}%</span>
                </div>
            </div>
            <div style="flex:1;border-left:1px solid #334155;padding-left:10px;">
                <span style="color:#94a3b8;font-size:13px;font-weight:bold;">📍 COORDINATE</span>
                <div class="geo-highlight" style="font-size:15px;margin-top:5px;color:#38bdf8;">
                    LON: {round(st.session_state.lon,4)}<br>
                    LAT: {round(st.session_state.lat,4)}
                </div>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)
      if _moon_dlg and st.button("Open moon calendar", key="moon_cal_btn"):
          st.session_state._moon_mo = 0
          st.session_state._moon_base = (target_date.year, target_date.month)
          _moon_calendar_dialog()

    # Transparency + Seeing + Dew Risk — 1 block, 3 cột (thay vị trí Position & Coordinate cũ)
    if _sky_q:
        _tc = _quality_color(_sky_q["transparency"])
        _sc = _quality_color(_sky_q["seeing"])
        _dc = _risk_color(_sky_q["dew_risk"])
        _tl = _quality_label(_sky_q["transparency"])
        _sl = _quality_label(_sky_q["seeing"])
        _dl = _risk_label(_sky_q["dew_risk"])
        st.markdown(f"""
        <div class="metric-card">
            <div style="display:flex;gap:8px;">
                <div style="flex:1;text-align:center;">
                    <div style="font-size:10.5px;color:#94a3b8;font-weight:700;letter-spacing:0.04em;">TRANSPARENCY</div>
                    <div style="font-size:22px;font-weight:800;color:{_tc};margin-top:4px;">{_sky_q["transparency"]}%</div>
                    <div style="font-size:11px;color:{_tc};opacity:0.85;margin-top:1px;">{_tl}</div>
                </div>
                <div style="flex:1;text-align:center;border-left:1px solid #334155;">
                    <div style="font-size:10.5px;color:#94a3b8;font-weight:700;letter-spacing:0.04em;">SEEING</div>
                    <div style="font-size:22px;font-weight:800;color:{_sc};margin-top:4px;">{_sky_q["seeing"]}%</div>
                    <div style="font-size:11px;color:{_sc};opacity:0.85;margin-top:1px;">{_sl}</div>
                </div>
                <div style="flex:1;text-align:center;border-left:1px solid #334155;">
                    <div style="font-size:10.5px;color:#94a3b8;font-weight:700;letter-spacing:0.04em;">DEW RISK</div>
                    <div style="font-size:22px;font-weight:800;color:{_dc};margin-top:4px;">{_sky_q["dew_risk"]}%</div>
                    <div style="font-size:11px;color:{_dc};opacity:0.85;margin-top:1px;">{_dl}</div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("""<style>
@media (min-width: 641px) {
    .metric-card { padding: 8px 14px !important; margin-bottom: 6px !important; }
}
</style>""", unsafe_allow_html=True)

    # Weather source selectbox + source label
    # Dynamic key theo weather_source → widget re-render đúng khi auto-fallback sang ECMWF
    # 3 lựa chọn cuối đều dùng dữ liệu Blend (JMA&ECMWF) cho mây/độ ẩm/gió...; chỉ khác cách tính SAO:
    #   MODEL = sao của mô hình | NK = sao Nippon Kishou (3 đêm đầu) | NK+MODEL = trung bình hai bên
    _BLEND = "🔀 Blend (JMA&ECMWF)"
    _MODE_OF = {"MODEL": "model", "NK": "nk", "NK+MODEL": "both"}
    _nk_ok = st.session_state.day_offset < 3      # Nippon Kishou chỉ có dữ liệu 3 đêm đầu
    source_options = ["JMA", "EU (ECMWF)", "MODEL", "NK", "NK+MODEL"]   # NK luôn chọn được; đêm 4–7 tự dùng sao của mô hình
    if st.session_state.weather_source == _BLEND:
        _pm = st.session_state.get("star_mode", "both")
        cur_src = {"model": "MODEL", "nk": "NK", "both": "NK+MODEL"}.get(_pm, "NK+MODEL")
    else:
        cur_src = st.session_state.weather_source if st.session_state.weather_source in source_options else "JMA"
    src_key = f"sel_source_{cur_src.replace(' ', '_').replace('(', '').replace(')', '').replace('+', 'p')}"
    def _src_disp(v):
        return {"MODEL": "🔀 JMA&ECMWF", "NK": "⭐ Nippon Kishou",
                "NK+MODEL": "🔀 Nippon Kishou & JMA&ECMWF"}.get(v, v)
    chosen = st.selectbox("src", source_options,
                          index=source_options.index(cur_src),
                          format_func=_src_disp,
                          label_visibility="collapsed", key=src_key)
    if chosen != cur_src:
        if chosen in _MODE_OF:
            st.session_state.weather_source = _BLEND
            st.session_state.star_mode = _MODE_OF[chosen]
        else:
            st.session_state.weather_source = chosen
        st.session_state["_nk_pref"] = None
        st.session_state._source_auto = False  # user chọn tay → không auto-switch nữa
        st.rerun()

    # ── BEST TODAY — thay vị trí 7-DAY FORECAST cũ (cùng kích thước) ─────────
    # Mỗi vùng: liệt kê các địa điểm có ít nhất 1 đêm trong 7 ngày tới OK (PERFECT / GOOD STARRY NIGHT).
    # Không có địa điểm nào → ghi "None" (xám). Muốn thêm/bớt vùng chỉ cần sửa _TH_REGIONS.
    _TH_REGIONS = ["kanto", "chubu", "tohoku", "hokkaido", "shikoku", "okinawa", "kyushu"]
    _TH_MAX_SHOW = 3   # số địa điểm hiển thị tối đa mỗi vùng (còn lại gộp thành +N)

    def _th_short(name):
        n = re.sub(r"^\d+\.\s*", "", name.rsplit(",", 1)[0])
        n = re.sub(r"[^\x00-\x7F]+", " ", n)
        n = re.sub(r"\s+", " ", n).strip()
        return n or name

    @st.cache_data(ttl=1800, show_spinner=False)
    def _week_highlight_data(source, day_key):
        """{region: [(short_name, full_name, tier, day_off), ...]} cho 7 đêm tới.
        Mỗi địa điểm lấy 1 đêm TỐT NHẤT của nó (PERFECT hơn GOOD, cùng hạng thì đêm sớm hơn).
        Chạy tuần tự (không thread) vì @st.cache_data không thread-safe khi write."""
        out = {}
        _wx_prefetch([(la, lo) for rk in _TH_REGIONS
                      for _nm, (la, lo) in _locs_for_region(rk, for_best_or_tonight=True)])
        _rank = {"PERFECT NIGHT": 0, "GOOD STARRY NIGHT": 1}
        for rk in _TH_REGIONS:
            hits = []
            for nm, (la, lo) in _locs_for_region(rk, for_best_or_tonight=True):
                best = None                       # (hạng, day_off, tier)
                for day_off in range(7):
                    res = _night_verdict_for_single_loc(la, lo, day_off=day_off)
                    tier = res["verdict"].get("tier") if res else None
                    if tier in _rank and (best is None or _rank[tier] < best[0]):
                        best = (_rank[tier], day_off, tier)
                        if best[0] == 0:
                            break
                if best:
                    hits.append((_th_short(nm), nm, best[2], best[1]))
            hits.sort(key=lambda x: (_rank[x[2]], x[3]))
            out[rk] = hits
        return out

    def _th_date(day_off):
        d = _night_base_jst + timedelta(days=day_off)
        return f"{d.month}/{d.day}, {('Mon','Tue','Wed','Thu','Fri','Sat','Sun')[d.weekday()]}"

    def _th_html(_th_data):
        _th_rows = ""
        for _rk in _TH_REGIONS:
            _hits = (_th_data or {}).get(_rk, [])
            _lbl_col = "#e2e8f0" if _hits else "#64748b"
            if _hits:
                _chips = ""
                for _sn, _fn, _tier, _off in _hits[:_TH_MAX_SHOW]:
                    _c = "#6ee7b7" if _tier == "PERFECT NIGHT" else "#93c5fd"
                    _chips += (f'<span title="{_fn} — {_tier}" style="color:{_c};font-weight:600;'
                               f'max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">'
                               f'{_sn}<span style="color:#cbd5e1;font-weight:400;font-size:9px;">({_th_date(_off)})</span></span>')
                if len(_hits) > _TH_MAX_SHOW:
                    _more = "&#10;".join(f"{h[1]} ({_th_date(h[3])})" for h in _hits[_TH_MAX_SHOW:])
                    _chips += (f'<span title="{_more}" style="color:#94a3b8;flex:0 0 auto;">'
                               f'+{len(_hits) - _TH_MAX_SHOW}</span>')
            elif _th_data is None:
                _chips = '<span style="color:#64748b;">loading…</span>'
            else:
                _chips = '<span style="color:#64748b;font-weight:600;">None</span>'
            _th_rows += (
                f'<div style="display:flex;align-items:flex-start;gap:4px;'
                f'background:rgba(255,255,255,0.04);border:1px solid #1e293b;border-radius:6px;'
                f'padding:0 5px;font-size:10px;line-height:14px;">'
                f'<span style="flex:0 0 50px;color:{_lbl_col};font-weight:700;">'
                f'{_REGION_LABELS.get(_rk, _rk.title())}</span>'
                f'<div style="display:flex;flex-wrap:wrap;column-gap:6px;min-width:0;flex:1;">{_chips}</div>'
                f'</div>'
            )
        _html = (
            '<div style="margin-top:0;">'
            '<div style="font-size:11px;color:#94a3b8;font-weight:700;line-height:14px;margin-bottom:2px;letter-spacing:0.5px;">'
            '\U0001f31f HIGHLIGHT THIS WEEK</div>'
            f'<div style="display:flex;flex-direction:column;gap:2px;width:100%;">{_th_rows}</div>'
            '</div>')
        return _html

    _cam_slot = st.container(key="cam_slot")   # Live Camera (tab Sky | Road) thay cho HIGHLIGHT THIS WEEK; nội dung nạp ở cuối script



with col_left:
    # CSS động cho 7 nút ngày: màu chữ từng nút (T2–T6 trắng, T7 vàng, CN/lễ đỏ) + nút đang chọn (cam)
    _sel_i = max(0, min(6, int(st.session_state.day_offset)))
    _dyn_btn_css = None
    _DAY_TXT = {_DAYCOL_NORMAL: "#bfdbfe", _DAYCOL_SAT: "#facc15", _DAYCOL_RED: "#f87171"}
    _dyn_parts = []
    for _i, _c in enumerate(_DAY_BTN_COLORS):
        _dyn_parts.append(
            f".st-key-nav1 .st-key-dbtn_{_i} button p{{color:{_DAY_TXT.get(_c, '#bfdbfe')} !important;}}"
        )
    _WD = "月火水木金土日"
    for _i, (_lb, _dd) in enumerate(zip(_DAY_BTN_LABELS, _DAY_BTN_DATES)):
        _sub = f"({_WD[_dd.weekday()]})" if "月" in _lb else f"{_dd.month}月{_dd.day}日({_WD[_dd.weekday()]})"
        _dyn_parts.append(
            f".st-key-nav1 .st-key-dbtn_{_i} button p::after{{content:\"{_sub}\";display:block;"
            "font-size:.68em;font-weight:600;opacity:.85;line-height:1;margin-top:3px;}"
        )
    _dyn_parts.append(
        f".st-key-nav1 .st-key-dbtn_{_sel_i} button{{"
        "background:linear-gradient(180deg,rgba(110,231,183,.62),rgba(16,185,129,.48) 55%,rgba(5,150,105,.55)) !important;border:1px solid rgba(167,243,208,.85) !important;border-bottom-color:rgba(167,243,208,.85) !important;"
        "box-shadow:0 3px 0 #065f46,0 7px 16px rgba(16,185,129,.45),0 0 18px rgba(52,211,153,.35),inset 0 1px 0 rgba(255,255,255,.55),inset 0 -2px 5px rgba(6,95,70,.40) !important;}}"
        f".st-key-nav1 .st-key-dbtn_{_sel_i} button::before{{opacity:1 !important;}}"
        f".st-key-nav1 .st-key-dbtn_{_sel_i} button p{{color:#ffffff !important;text-shadow:0 1px 6px rgba(0,0,0,.45) !important;}}"
    )
    _dyn_btn_css = "<style>" + "".join(_dyn_parts) + "</style>"
    # Inject CSS:
    # 1. Orange styling for date selectbox (nav2)
    # 2. Compact styling for location selectbox (nav3) — smaller font, tighter padding
    st.markdown("""
<style>
/* ── Pull col_left content closer to map ── */
.st-key-nav_box { margin-top: -58px !important; }
@media (min-width: 601px) { .stHorizontalBlock:has(.st-key-nav_box) > [data-testid="stColumn"]:last-child { margin-top: -93px !important; } }

/* LPM button is now a floating map control (bottomright) */

/* ── NAV BOX: khung ngoài chứa 2 hàng con ──────────────────────────────────
   nav_row1: ⬅️  date  ➡️   → luôn nằm 1 hàng (no-wrap)
   nav_row2: location  LPM  → luôn nằm 1 hàng (no-wrap)
   - PC (rộng ≥ 600px): nav_row1 và nav_row2 nằm cùng 1 hàng ngang
   - iPhone (< 600px):  nav_row1 hàng trên, nav_row2 hàng dưới
   Cấu trúc DOM: .st-key-nav_box → stVerticalBlock → stElementContainer ×2
                 (mỗi cái wrap 1 sub-container nav_row1 / nav_row2)       */

/* --- nav_box: outer flex row, wrap trên mobile --- */
.st-key-nav_box,
.st-key-nav_box > div,
.st-key-nav_box [data-testid="stVerticalBlockBorderWrapper"],
.st-key-nav_box [data-testid="stVerticalBlockBorderWrapper"] > div {
    width: 100% !important;
}
.st-key-nav_box > div > [data-testid="stVerticalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 6px !important;
    width: 100% !important;
    background: rgba(255,255,255,0.03);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 6px;
    box-sizing: border-box;
}
/* Mỗi stElementContainer con trực tiếp của nav_box → chiếm auto */
.st-key-nav_box > div > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
    margin: 0 !important;
    flex: 0 0 auto;
}

/* ── 7 nút chọn ngày: 1 hàng duy nhất (PC & iPhone), nút kiểu 3D ── */
.st-key-nav_box > div > [data-testid="stVerticalBlock"],
div.st-key-nav_box[data-testid="stVerticalBlock"] { display: block !important; }
div.st-key-nav_box[data-testid="stVerticalBlock"] {
    background: rgba(255,255,255,0.03); border: 1px solid #1e293b; border-radius: 10px;
    padding: 4px 4px 0 4px; box-sizing: border-box; width: 100% !important; row-gap: 0 !important;
}
.st-key-nav1,
.st-key-nav1 > div,
.st-key-nav1 [data-testid="stVerticalBlockBorderWrapper"],
.st-key-nav1 [data-testid="stVerticalBlockBorderWrapper"] > div { width: 100% !important; }
div.st-key-nav1[data-testid="stVerticalBlock"],
.st-key-nav1 [data-testid="stVerticalBlock"] {
    display: grid !important;
    grid-template-columns: repeat(7, minmax(0, 1fr)) !important;
    grid-auto-flow: row !important;
    gap: 5px !important;
    width: 100% !important;
    padding: 0 0 5px 0 !important; margin: 0 !important;
    background: none !important; border: 0 !important; border-radius: 0 !important; box-shadow: none !important;
    overflow: visible !important;
    container-type: inline-size;
}
.st-key-nav1 [data-testid="stElementContainer"], .st-key-nav1 [data-testid="stButton"], .st-key-nav1 [data-testid="stLayoutWrapper"] { height: auto !important; min-height: 0 !important; overflow: visible !important; }
.st-key-nav1 [data-testid="stElementContainer"],
.st-key-nav1 [data-testid="stLayoutWrapper"] { margin: 0 !important; width: 100% !important; min-width: 0 !important; }
.st-key-nav1 [data-testid="stButton"] { width: 100% !important; }
.st-key-nav1 [data-testid="stButton"] button {
    width: 100% !important; min-width: 0 !important; min-height: 0 !important; height: 36px !important;
    padding: 0 !important; border-radius: 8px !important;
    background: linear-gradient(180deg, rgba(59,130,246,.20), rgba(30,64,175,.14)) !important;
    border: 1px solid rgba(96,165,250,.45) !important;
    box-shadow: 0 3px 0 #1e3a8a, 0 5px 6px rgba(0,0,0,.55) !important;
    line-height: 1 !important; white-space: nowrap !important; overflow: hidden !important;
    position: relative; cursor: pointer;
    transition: transform .12s ease, box-shadow .12s ease, filter .15s ease !important;
}
.st-key-nav1 [data-testid="stButton"] button::before {
    content: ""; position: absolute; left: 6%; right: 6%; top: 1px; height: 42%;
    border-radius: 8px 8px 14px 14px; opacity: 0;
    background: linear-gradient(180deg, rgba(255,255,255,.32), rgba(255,255,255,0));
    pointer-events: none;
}
.st-key-nav1 [data-testid="stButton"] button p {
    margin: 0 !important; line-height: 1 !important; white-space: nowrap !important;
    font-weight: 800 !important; letter-spacing: -0.3px !important; color: #bfdbfe;
    font-size: clamp(8px, 2.3vw, 12px) !important; position: relative; z-index: 1;
}
@supports (width: 1cqw) {
    .st-key-nav1 [data-testid="stButton"] button p { font-size: clamp(8px, 2.6cqw, 12px) !important; }
}
.st-key-nav1 [data-testid="stButton"] button:hover { transform: translateY(-1px) !important; filter: brightness(1.25) !important; border-color: rgba(147,197,253,.7) !important; outline: none !important; }
.st-key-nav1 [data-testid="stButton"] button:focus { outline: none !important; }
.st-key-nav1 [data-testid="stButton"] button:active {
    transform: translateY(1px) !important; filter: brightness(.95) !important;
    box-shadow: 0 1px 0 #1e3a8a !important;
}

/* nav2 (location+LPM) removed — now shown as floating label on map */

</style>""" + _dyn_btn_css, unsafe_allow_html=True)

    # Nav controls — 7 nút ngày (đêm 0 … đêm 6) trên 1 hàng
    def _pick_day(i):
        st.session_state.day_offset = i
        st.session_state.sel_date = date_options[i]

    nav_box = st.container(key="nav_box")
    with nav_box:
        with st.container(key="nav1"):
            for _i, _lb in enumerate(_DAY_BTN_LABELS):
                st.button(_lb, key=f"dbtn_{_i}", on_click=_pick_day, args=(_i,))

    # Table — custom styled HTML card
    if weather_table_data:
        # Hiện badge nếu đang dùng fallback endpoint
        if _ep_label == "no_jma":
            st.markdown('<div style="background:#422006;border:1px solid #f97316;border-radius:8px;'
                        'padding:6px 14px;margin-bottom:8px;font-size:13px;color:#fed7aa;">'
                        '⚠️ JMA MSM サーバーエラー — 代わりに <b>ECMWF のみ</b> を使用しています</div>',
                        unsafe_allow_html=True)
        elif _ep_label == "jma_only":
            st.markdown('<div style="background:#422006;border:1px solid #f97316;border-radius:8px;'
                        'padding:6px 14px;margin-bottom:8px;font-size:13px;color:#fed7aa;">'
                        '⚠️ ECMWF サーバーエラー — 代わりに <b>JMA のみ</b> を使用しています</div>',
                        unsafe_allow_html=True)
        def _cloud_icon_cell(pct_str, precip_val=0.0, temp_val=None, spread=None, popup_up=False):
            pct = int(pct_str.replace('%',''))
            if precip_val is not None and precip_val > 0.5:
                if temp_val is not None and temp_val < 1.0:
                    icon, col = '\u2744\ufe0f', '#93c5fd'
                elif pct > 70:
                    icon, col = '\u26c8\ufe0f', '#f87171'
                else:
                    icon, col = '\U0001f327\ufe0f', '#60a5fa'
            elif pct <= 20:
                icon, col = '\u2600\ufe0f', '#fbbf24'
            elif pct <= 45:
                icon, col = '\u26c5', '#fcd34d'
            elif pct <= 70:
                icon, col = '\U0001f325\ufe0f', '#94a3b8'
            else:
                icon, col = '\u2601\ufe0f', '#64748b'
            # Popup cảnh báo: hàng cuối bảng → mở LÊN TRÊN (bên dưới sẽ bị khung bảng overflow:hidden che mất)
            _pop_pos = "bottom:100%;margin-bottom:2px;" if popup_up else "top:100%;margin-top:2px;"
            return (f'<div style="display:flex;align-items:center;gap:3px;white-space:nowrap;">'
                    f'<span class="wx-ci" style="font-size:18px;line-height:1;">{icon}</span>'
                    f'<span class="wx-cp" style="font-size:14px;color:{col};font-weight:700;margin-left:2px;">{pct_str}</span>'
                    + (f'<details name="spreadwarn" style="display:inline-block;position:relative;">'
                       f'<summary '
                       f'style="display:inline-block;list-style:none;cursor:pointer;font-size:13px;color:#f59e0b;padding:0 2px;">\u26a0</summary>'
                       f'<div style="position:absolute;z-index:30;left:0;{_pop_pos}background:#0f172a;'
                       f'border:1px solid #f59e0b;border-radius:6px;padding:4px 8px;font-size:11px;color:#fde68a;'
                       f'font-weight:600;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,0.6);">'
                       f'JMAとECMWFの差：{int(round(spread))}%</div></details>'
                       if (spread is not None and spread > _SPREAD_WARN_PCT) else '')
                    + '</div>')

        def _wind_icon(ws_str):
            ws = float(ws_str.replace('m/s',''))
            if ws < 2:   icon,col = '','#94a3b8'
            elif ws < 5: icon,col = '','#60a5fa'
            else:        icon,col = '','#f97316'
            return f'<span style="color:{col};white-space:nowrap;">{icon} {ws_str}</span>'

        # Sao mỗi giờ theo chế độ: model = mô hình | nk = Nippon Kishou (3 đêm đầu, sau đó dùng mô hình)
        # | both = trung bình hai bên (3 đêm đầu), sau đó chỉ mô hình. Mây/ẩm/gió luôn từ JMA&ECMWF.
        _smode = st.session_state.get("star_mode", "both")
        if st.session_state.day_offset >= 3:
            _smode = "model"            # Nippon Kishou chỉ có 3 đêm đầu
        _nk_map = {}
        if st.session_state.weather_source == "🔀 Blend (JMA&ECMWF)" and _smode in ("nk", "both"):
            try:
                _nk_map = _nk_star_fetch(round(float(st.session_state.lat), 3),
                                         round(float(st.session_state.lon), 3))
            except Exception:
                _nk_map = {}
        _star_tip = ("Nippon Kishou Star Index (nights 1–3; JMA&ECMWF afterwards)" if _smode == "nk"
                     else "Average of Nippon Kishou Star Index and JMA&ECMWF")
        _night_d = target_date.date()
        _nk_hits = 0
        rows_html = ''
        for i, row in enumerate(weather_table_data):
            bg = 'rgba(234,88,12,0.10)' if i % 2 == 0 else 'rgba(194,65,12,0.06)'
            time_lbl = row['⏰']
            cloud_cell = _cloud_icon_cell(row['☁️'], row.get('_precip', 0.0), row.get('_temp'), row.get('_spread'),
                                          popup_up=(i >= len(weather_table_data) - 3))
            humid_val  = row['💧']
            try:
                _tt = f"{int(round(float(row.get('_temp'))))}°"
            except (TypeError, ValueError):
                _tt = ""
            humid_cell = (f'<span style="color:#fde68a;">{_tt}</span><span style="color:#9a6a45;">/</span>{humid_val}'
                          if _tt else humid_val)
            wind_cell  = _wind_icon(row['💨'])
            _own = row.get('_stars')
            if _own is None:
                _own = str(row['📸']).count('⭐')
            _hh = int(time_lbl[:2])
            _key = f"{(_night_d if _hh >= 18 else _night_d + timedelta(days=1)):%Y-%m-%d}T{_hh:02d}"
            _nk_v = _nk_map.get(_key)
            _nk_hits += _nk_v is not None
            _sv = (_nk_v if _nk_v is not None else _own) if _smode == "nk" else _star_value(_own, _nk_v)
            stars = _half_star_html(_sv)
            rows_html += (
                f'<tr style="background:{bg};">'
                f'<td style="padding:8px 6px;font-weight:700;color:#fb923c;white-space:nowrap;">{time_lbl}</td>'
                f'<td style="padding:8px 6px;overflow:visible;">{cloud_cell}</td>'
                f'<td class="wx-th" style="padding:8px 6px;color:#fb923c;font-size:13px;white-space:nowrap;">{humid_cell}</td>'
                f'<td style="padding:8px 6px;color:#fb923c;white-space:nowrap;">{wind_cell}</td>'
                f'<td class="wx-stars" style="padding:8px 4px;font-size:22px;line-height:1;letter-spacing:0;white-space:nowrap;">{stars}</td>'
                f'</tr>'
            )

        table_html = f"""
<div class="wx-card">
  <table class="wx-table">
    <thead>
      <tr style="background:linear-gradient(90deg,rgba(154,52,18,0.95),rgba(110,36,10,0.80));">
        <th style="padding:11px 8px;text-align:left;color:#fdba74;font-weight:700;width:13%;">⏰</th>
        <th style="padding:11px 8px;text-align:left;color:#fdba74;font-weight:700;width:22%;">🌤️</th>
        <th title="Temperature / Humidity" style="padding:11px 8px;text-align:left;color:#fdba74;font-weight:700;width:19%;white-space:nowrap;">🌡️/💧</th>
        <th style="padding:11px 8px;text-align:left;color:#fdba74;font-weight:700;width:20%;">💨</th>
        <th title="{_star_tip if _nk_hits else ''}" style="padding:11px 6px;text-align:left;color:#fdba74;font-weight:700;width:26%;">📸</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>"""
        if len(weather_table_data) < 13:
            st.markdown('<div style="background:#422006;border:1px solid #f97316;border-radius:8px;'
                        'padding:6px 14px;margin-bottom:8px;font-size:13px;color:#fed7aa;">'
                        f'⚠️ この夜のデータが一部取得できませんでした（{len(weather_table_data)}/13 時間）。'
                        '「🔄 再試行」またはページ再読み込みをお試しください。</div>',
                        unsafe_allow_html=True)
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        # Hiển thị nguyên nhân thực tế thay vì hardcode "502 Bad Gateway"
        if _last_error == "timeout":
            _err_title = "⚠️ Open-Meteo API がタイムアウトしました"
            _err_detail = (
                'リクエストが <b>25秒</b> 以内に応答しませんでした。'
                'サーバーが混雑している可能性があります。<br><br>'
                '<span style="color:#94a3b8;">通常は数分で回復します。'
                '<b>再試行</b> ボタンでキャッシュを削除して再取得してください。</span>'
            )
        elif _last_error and _last_error.startswith("HTTP 5"):
            _code = _last_error.split(" ")[1]
            _err_title = f"⚠️ Open-Meteo API が一時的に応答していません"
            _err_detail = (
                f'サーバー <code style="color:#fbbf24;">api.open-meteo.com</code> が '
                f'<b>{_code} エラー</b> を返しました — これは提供元側の問題で、'
                'アプリ側のエラーではありません。<br><br>'
                '<span style="color:#94a3b8;">通常5～30分で自動的に回復します。'
                '<b>再試行</b> ボタンでキャッシュを削除して再取得してください。</span>'
            )
        elif _last_error and _last_error.startswith("connection_error"):
            _err_title = "⚠️ Open-Meteo API に接続できません"
            _err_detail = (
                'ネットワーク接続エラーが発生しました。'
                'インターネット接続を確認してください。<br><br>'
                '<span style="color:#94a3b8;"><b>再試行</b> ボタンでキャッシュを削除して再取得してください。</span>'
            )
        else:
            _err_title = "⚠️ Open-Meteo API が一時的に応答していません"
            _err_detail = (
                f'予期しないエラーが発生しました'
                + (f'（詳細: <code style="color:#fbbf24;">{_last_error}</code>）' if _last_error else '')
                + '。<br><br>'
                '<span style="color:#94a3b8;">通常は数分で回復します。'
                '<b>再試行</b> ボタンでキャッシュを削除して再取得してください。</span>'
            )
        st.markdown(f"""
<div style="background:#1e293b;border:1px solid #ef4444;border-radius:12px;padding:20px 24px;margin-top:8px;">
    <div style="font-size:18px;font-weight:700;color:#ef4444;margin-bottom:8px;">
        {_err_title}
    </div>
    <div style="color:#cbd5e1;font-size:14px;line-height:1.7;">
        {_err_detail}
    </div>
</div>""", unsafe_allow_html=True)
        if st.button("🔄 再試行", key="btn_retry_weather"):
            st.cache_data.clear(); _WX_RAW_CACHE.clear()
            st.rerun(scope="app")

# ── CLEAR SKY CHART — 3 ngày × 24 giờ (kiểu Clear Sky Chart, thay cho 7-DAY FORECAST) ──
# Mỗi hàng = 1 chỉ số, mỗi ô = 1 giờ (giờ địa phương). Dữ liệu lấy từ hourly_data đã fetch
# sẵn → đổi địa điểm là tự cập nhật. Màu: xanh đậm = tốt (trời quang), trắng = xấu (mây dày).
_CSC_DAYS = 7
_CSC_BG = (15, 23, 42)
_CSC_DAY_COLORS = ["#facc15", "#f8fafc", "#f9a8d4", "#86efac", "#7dd3fc", "#fdba74", "#c4b5fd"]
_CSC_CLOUD_STOPS = [(0, (10, 36, 99)), (20, (29, 78, 216)), (40, (59, 130, 246)),
                    (60, (147, 197, 253)), (80, (219, 234, 254)), (100, (255, 255, 255))]
_CSC_HUMID_STOPS = [(0, (10, 36, 99)), (30, (59, 130, 246)), (50, (34, 197, 94)),
                    (70, (250, 204, 21)), (85, (249, 115, 22)), (100, (220, 38, 38))]
_CSC_TEMP_STOPS = [(-10, (76, 29, 149)), (0, (37, 99, 235)), (8, (34, 211, 238)),
                   (15, (34, 197, 94)), (22, (250, 204, 21)), (30, (249, 115, 22)), (38, (220, 38, 38))]

def _csc_rgb(stops, v):
    if v <= stops[0][0]:
        return stops[0][1]
    if v >= stops[-1][0]:
        return stops[-1][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if v <= p1:
            t = (v - p0) / float(p1 - p0)
            return tuple(c0[i] + (c1[i] - c0[i]) * t for i in range(3))
    return stops[-1][1]

def _csc_hex(rgb, f=1.0):
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, rgb[i] * f + _CSC_BG[i] * (1.0 - f)))) for i in range(3))

def _csc_dark_hex(sun_alt, moon_alt, moon_illum):
    b = 1.0 if sun_alt >= 0 else max(0.0, (sun_alt + 18.0) / 18.0) ** 1.5
    if moon_alt > 0:
        b = max(b, (moon_illum / 100.0) * min(1.0, moon_alt / 25.0) * 0.55)
    return "#%02x%02x%02x" % (int(15 + 240 * b), int(23 + 220 * b), int(42 + 150 * b))

def _csc_get(hourly, field, idx, order, bare=True):
    for sfx in order:
        lst = hourly.get(f"{field}{sfx}", [])
        if idx < len(lst) and lst[idx] is not None:
            return float(lst[idx])
    if bare:
        lst = hourly.get(field, [])
        if idx < len(lst) and lst[idx] is not None:
            return float(lst[idx])
    return None

@st.cache_data(ttl=86400, show_spinner=False)
def _csc_astro_grid(lat, lon, d0_str, utc_off_h, n_days):
    d0 = datetime.strptime(d0_str, "%Y-%m-%d")
    sun, moon = {}, {}
    for d in range(n_days):
        dd = d0 + timedelta(days=d)
        for h in range(24):
            sun[(d, h)] = calculate_exact_sun_altitude_ephem(lat, lon, dd.year, dd.month, dd.day, h, utc_off_h)
            moon[(d, h)] = calculate_exact_moon_altitude_ephem(lat, lon, dd.year, dd.month, dd.day, h, utc_off_h)
    return sun, moon

def _csc_build_html(hourly, lat, lon, utc_off_s, target_dt, now_local):
    times = hourly.get("time", []) if hourly else []
    if not times:
        return None
    idx_of = {t: i for i, t in enumerate(times)}
    d0 = datetime.strptime(times[0][:10], "%Y-%m-%d")
    utc_off_h = utc_off_s / 3600.0
    sun_g, moon_g = _csc_astro_grid(lat, lon, times[0][:10], utc_off_h, _CSC_DAYS)
    illum = {d: get_moon_phase_percent(d0 + timedelta(days=d))[0] for d in range(_CSC_DAYS)}
    cols = [(d, d0 + timedelta(days=d), h) for d in range(_CSC_DAYS) for h in range(24)]
    n = len(cols)
    ALL = ("_jma_msm", "_ecmwf_ifs025")

    recs = []
    for d, day, h in cols:
        idx = idx_of.get(f"{day.strftime('%Y-%m-%d')}T{h:02d}:00")
        r = {"cloud": None, "src": "", "ecm": None, "hum": None, "wind": None, "temp": None}
        if idx is not None:
            c_jma = _csc_get(hourly, "cloud_cover", idx, ("_jma_msm",), bare=False)
            c_ecm = _csc_get(hourly, "cloud_cover", idx, ("_ecmwf_ifs025",), bare=False)
            if c_jma is not None:
                r["cloud"], r["src"] = c_jma, "JMA"
            elif c_ecm is not None:
                r["cloud"], r["src"] = c_ecm, "ECMWF"
            r["ecm"] = c_ecm
            r["hum"] = _csc_get(hourly, "relative_humidity_2m", idx, ALL)
            r["wind"] = _csc_get(hourly, "wind_speed_10m", idx, ALL)
            r["temp"] = _csc_get(hourly, "temperature_2m", idx, ALL)
        sa = sun_g.get((d, h), -90.0)
        ma = moon_g.get((d, h), -90.0)
        r["sun"], r["moon"] = sa, ma
        r["dim"] = 1.0   # giữ đúng màu theo lượng mây (trước đây ban ngày bị pha tối -> ra màu xám)
        recs.append(r)

    def _tt(i):
        _, day, h = cols[i]
        return f"{day.month}/{day.day} {h:02d}:00"

    def _edge(i):
        d, day, h = cols[i]
        b0 = datetime(day.year, day.month, day.day, h)
        if b0 <= now_local < b0 + timedelta(hours=1):
            return "box-shadow:inset 4px 0 0 0 #facc15;"
        if h == 0 and d > 0:
            return "box-shadow:inset 2px 0 0 0 #ef4444;"
        return ""

    hatch = "repeating-linear-gradient(45deg,#1e293b,#1e293b 2px,#334155 2px,#334155 3px)"
    lab = "font-family:Consolas,'Courier New',monospace;font-size:11px;line-height:13px;color:#e2e8f0;white-space:nowrap;"

    def _cell(i, bg, tip, h_px=13):
        _m = ' data-m="1"' if (cols[i][2] == 0 and cols[i][0] > 0) else ''
        return f'<div data-i="{i}"{_m} title="{tip}" style="height:{h_px}px;background:{bg};{_edge(i)}"></div>'

    def _na(i, name):
        return _cell(i, hatch, f"{_tt(i)} {name}: n/a")

    stick = "position:sticky;left:0;z-index:2;background:#000;"

    def _row(label, cells, label_bg=""):
        lb = f"background:{label_bg};color:#0f172a;padding:0 3px;" if label_bg else ""
        return f'<div style="{lab}{stick}{lb}">{label}</div>' + "".join(cells)

    # Khung ngoài (viền + chú thích cuối) ĐỨNG YÊN; chỉ lưới #sc bên trong cuộn ngang.
    p = [f'<div style="box-sizing:border-box;background:#000;border:1px solid #334155;border-radius:10px;padding:8px 10px;">'
         f'<div id="sc" style="overflow-x:auto;cursor:grab;user-select:none;"><div style="width:max(233.34%,1773px);box-sizing:border-box;">'
         f'<div style="display:grid;grid-template-columns:max-content repeat({n},minmax(0,1fr));column-gap:1px;row-gap:1px;">']

    # Header: ngày + giờ
    p.append(f'<div style="{lab}{stick}font-size:10px;color:#94a3b8;">Local Time</div>')
    for d in range(_CSC_DAYS):
        day = d0 + timedelta(days=d)
        col = _CSC_DAY_COLORS[d % len(_CSC_DAY_COLORS)]
        p.append(f'<div style="grid-column:span 24;{lab}color:{col};overflow:hidden;">'
                 f'{day.strftime("%Y-%m-%d")} {day.strftime("%a")}</div>')
    p.append(f'<div style="{stick}"></div>')
    for d, day, h in cols:
        col = _CSC_DAY_COLORS[d % len(_CSC_DAY_COLORS)]
        txt = str(h) if h % 3 == 0 else ""
        p.append(f'<div style="{lab}font-size:9px;line-height:12px;color:{col};overflow:visible;">{txt}</div>')

    # Nhóm 1: bầu trời
    cells = []
    for i, r in enumerate(recs):
        if r["cloud"] is None:
            cells.append(_na(i, "Cloud"))
        else:
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_CLOUD_STOPS, r["cloud"]), r["dim"]),
                               f'{_tt(i)} Cloud ({r["src"]}): {int(round(r["cloud"]))}%'))
    p.append(_row("Cloud Cover:", cells))

    cells = []
    for i, r in enumerate(recs):
        if r["ecm"] is None:
            cells.append(_na(i, "ECMWF"))
        else:
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_CLOUD_STOPS, r["ecm"]), r["dim"]),
                               f'{_tt(i)} ECMWF cloud: {int(round(r["ecm"]))}%'))
    p.append(_row("ECMWF Cloud:", cells))

    cells = []
    for i, r in enumerate(recs):
        if r["cloud"] is None:
            cells.append(_na(i, "Transparency"))
        else:
            tr = 100 - r["cloud"] * 0.9 - max(0, (r["hum"] or 0) - 60) * 0.5
            tr = max(0, min(100, tr))
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_CLOUD_STOPS, 100 - tr), r["dim"]),
                               f'{_tt(i)} Transparency: {int(round(tr))}%'))
    p.append(_row("Transparency:", cells))

    cells = []
    for i, r in enumerate(recs):
        if r["cloud"] is None:
            cells.append(_na(i, "Seeing"))
        else:
            atm = max(0, min(100, 100 - max(0, (r["wind"] or 0) - 2) * 9))
            se = atm * max(0, 100 - r["cloud"]) / 100.0
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_CLOUD_STOPS, 100 - se), r["dim"]),
                               f'{_tt(i)} Seeing: {int(round(se))}%'))
    p.append(_row("Seeing:", cells))

    cells = [_cell(i, _csc_dark_hex(r["sun"], r["moon"], illum.get(cols[i][0], 0.0)),
                   f'{_tt(i)} sun {r["sun"]:.0f}° / moon {r["moon"]:.0f}°', 8)
             for i, r in enumerate(recs)]
    p.append(_row("Darkness:", cells, label_bg="#94a3b8"))

    p.append('<div style="grid-column:1/-1;height:10px;"></div>')

    # Nhóm 2: mặt đất
    cells = []
    for i, r in enumerate(recs):
        if r["wind"] is None:
            cells.append(_na(i, "Wind"))
        else:
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_CLOUD_STOPS, min(100, r["wind"] / 10.0 * 100))),
                               f'{_tt(i)} Wind: {r["wind"]:.1f} m/s'))
    p.append(_row("Wind:", cells))

    cells = []
    for i, r in enumerate(recs):
        if r["hum"] is None:
            cells.append(_na(i, "Humidity"))
        else:
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_HUMID_STOPS, r["hum"])),
                               f'{_tt(i)} Humidity: {int(round(r["hum"]))}%'))
    p.append(_row("Humidity:", cells))

    cells = []
    for i, r in enumerate(recs):
        if r["temp"] is None:
            cells.append(_na(i, "Temp"))
        else:
            cells.append(_cell(i, _csc_hex(_csc_rgb(_CSC_TEMP_STOPS, r["temp"])),
                               f'{_tt(i)} Temperature: {r["temp"]:.1f}°C'))
    p.append(_row("Temperature:", cells))

    # Thanh đêm đang chọn (18:00 → 06:00)
    sel_a = datetime(target_dt.year, target_dt.month, target_dt.day, 18)
    sel_b = sel_a + timedelta(hours=12)
    p.append('<div style="grid-column:1/-1;height:4px;"></div>')
    p.append(f'<div style="{lab}{stick}font-size:10px;color:#fb923c;">Night</div>')
    for d, day, h in cols:
        b0 = datetime(day.year, day.month, day.day, h)
        bg = "#fb923c" if (sel_a <= b0 < sel_b) else "transparent"
        p.append(f'<div style="height:3px;background:{bg};"></div>')
    p.append('</div></div>')  # grid + wide; cuộn kết thúc ở đây
    p.append('</div>')  # đóng #sc

    _sel_lbl = "Tonight" if st.session_state.get("day_offset", 0) == 0 else "Selected night"
    p.append('<div style="display:flex;flex-wrap:nowrap;white-space:nowrap;align-items:center;gap:8px;margin-top:8px;'
             'font-size:10px;color:#94a3b8;font-family:sans-serif;">'
             '<span>Clear</span><div style="width:56px;height:6px;border-radius:3px;'
             'background:linear-gradient(90deg,#0a2463,#1d4ed8,#3b82f6,#93c5fd,#dbeafe,#ffffff);"></div>'
             '<span>Overcast</span>'
             '<span><span style="color:#facc15;">|</span> now</span>'
             '<span><span style="color:#ef4444;">|</span> midnight</span>'
             f'<span><span style="color:#fb923c;">&#9632;</span> {_sel_lbl}</span>'
             '</div>')
    p.append('</div>')  # đóng khung ngoài (sau chú thích)
    _sel_idx = next((i for i, (d, day, h) in enumerate(cols)
                     if sel_a <= datetime(day.year, day.month, day.day, h) < sel_b), 0)
    return "".join(p), _sel_idx, n

st.markdown("---")
st.markdown(f'### 🌌 Clear Sky Forecast 7 days for "{_disp_name_html(st.session_state.location_name)}"', unsafe_allow_html=True)
_csc_now_local = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(seconds=_loc_utc_offset)
_csc_res = _csc_build_html(hourly_data, st.session_state.lat, st.session_state.lon,
                           _loc_utc_offset, target_date, _csc_now_local)
if _csc_res:
    import streamlit.components.v1 as _csc_components
    _csc_html, _csc_sel, _csc_n = _csc_res
    _csc_d0 = datetime.strptime(hourly_data["time"][0][:10], "%Y-%m-%d")
    _csc_start_ms = int(((_csc_d0 - datetime(1970, 1, 1)).total_seconds() - _loc_utc_offset) * 1000)   # 00:00 địa phương của cột đầu, theo epoch UTC
    _csc_js = (r'''(function(){var sc=document.getElementById("sc");if(!sc)return;
var down=false,sx=0,sl=0;
sc.addEventListener("mousedown",function(e){down=true;sx=e.pageX;sl=sc.scrollLeft;sc.style.cursor="grabbing";});
window.addEventListener("mouseup",function(){down=false;sc.style.cursor="grab";});
window.addEventListener("mousemove",function(e){if(!down)return;e.preventDefault();sc.scrollLeft=sl-(e.pageX-sx);});
var SEL=__SEL__,N=__N__,START=__START__,LAB=105,cur=-1;
function nowIdx(){var i=Math.floor((Date.now()-START)/3600000);return Math.max(0,Math.min(N-1,i));}
function cellX(i){var c=sc.querySelector('[data-i="'+i+'"]');return c?c.getBoundingClientRect().left-sc.getBoundingClientRect().left+sc.scrollLeft:0;}
function colW(){var a=sc.querySelector('[data-i="0"]');return a?a.getBoundingClientRect().width:10;}
function base(c){c.style.boxShadow=c.getAttribute('data-m')?'inset 2px 0 0 0 #ef4444':'';}
function mark(i){
  if(cur>=0){sc.querySelectorAll('[data-i="'+cur+'"]').forEach(base);}
  sc.querySelectorAll('[data-i="'+i+'"]').forEach(function(c){c.style.boxShadow='inset 4px 0 0 0 #facc15';});
  cur=i;
}
// Mỗi giờ: vạch vàng "now" dịch sang cột mới; nếu khung đang căn theo "now" thì cuộn để "now" luôn là cột đầu tiên
function tick(first){
  var i=nowIdx(); if(!first&&i===cur)return;
  var aligned=first||Math.abs(sc.scrollLeft-Math.max(0,cellX(cur)-LAB))<=colW()*1.5;
  mark(i);
  if(aligned){sc.scrollTo({left:Math.max(0,cellX(i)-LAB),behavior:first?"auto":"smooth"});}
}
sc.querySelectorAll('[data-i]').forEach(base);          // bỏ vạch "now" do Python vẽ sẵn
if(SEL>=60){mark(nowIdx());sc.scrollLeft=Math.max(0,SEL/N*sc.scrollWidth-sc.clientWidth*0.25);}   // đêm chọn ở xa: giữ như cũ
else{tick(true);}
setInterval(function(){tick(false);},30000);
document.addEventListener("visibilitychange",function(){if(!document.hidden)tick(false);});
})();'''
               .replace("__SEL__", str(int(_csc_sel))).replace("__N__", str(int(_csc_n)))
               .replace("__START__", str(_csc_start_ms)))
    _csc_doc = (
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
        'html,body{margin:0;padding:0;background:transparent;}'
        '#sc{scrollbar-width:thin;scrollbar-color:#475569 #0f172a;}'
        '#sc::-webkit-scrollbar{height:8px;}#sc::-webkit-scrollbar-thumb{background:#475569;border-radius:4px;}'
        '</style></head><body>' + _csc_html + '<script>' + _csc_js + '</script></body></html>')
    _csc_components.html(_csc_doc, height=212)
else:
    st.caption("Clear Sky Forecast: weather data unavailable.")

# ── LIVE SKY CAMERA (Weathernews) ─────────────────────────────────────────────
# Tokyo mặc định → 1 camera ngẫu nhiên ở trung tâm Tokyo (giữ nguyên trong 1 phiên).
# Chọn sao / điểm khác → camera của tỉnh chứa điểm đó (hoặc tỉnh của sao gần nhất ≤60km).
# Tất cả URL lấy từ chính trang https://weathernews.jp/onebox/livecam/
_LC_BASE = "https://weathernews.jp/onebox/livecam/"
_LC_TOKYO_CENTER = [   # (camera id, tên) — đều nằm trong 23 quận trung tâm
    ("410000116",    "東京タワー Tokyo Tower"),
    ("410001395",    "新宿高層ビル群 Shinjuku"),
    ("410000685",    "上野 Ueno"),
    ("7CDDE906B8B7", "港区港南 Minato-Konan"),
    ("7CDDE907BFAF", "千代田区外神田 Chiyoda-Sotokanda"),
    ("7CDDE9089FF1", "港区南青山 Minato-Minamiaoyama"),
    ("410001507",    "中央区箱崎 Chuo-Hakozaki"),
]
_LC_PREF = {   # tỉnh (đuôi tên địa điểm) → (đường dẫn trang camera, tên tiếng Nhật)
    "Hokkaido": ("hokkaido/", "北海道"),
    "Aomori": ("tohoku/aomori/", "青森"), "Iwate": ("tohoku/iwate/", "岩手"),
    "Akita": ("tohoku/akita/", "秋田"), "Miyagi": ("tohoku/miyagi/", "宮城"),
    "Yamagata": ("tohoku/yamagata/", "山形"), "Fukushima": ("tohoku/fukushima/", "福島"),
    "Tokyo": ("kanto/tokyo/", "東京"), "Kanagawa": ("kanto/kanagawa/", "神奈川"),
    "Saitama": ("kanto/saitama/", "埼玉"), "Chiba": ("kanto/chiba/", "千葉"),
    "Ibaraki": ("kanto/ibaraki/", "茨城"), "Tochigi": ("kanto/tochigi/", "栃木"),
    "Gunma": ("kanto/gunma/", "群馬"),
    "Shizuoka": ("chubu/shizuoka/", "静岡"), "Aichi": ("chubu/aichi/", "愛知"),
    "Gifu": ("chubu/gifu/", "岐阜"), "Yamanashi": ("chubu/yamanashi/", "山梨"),
    "Nagano": ("chubu/nagano/", "長野"), "Niigata": ("chubu/niigata/", "新潟"),
    "Toyama": ("chubu/toyama/", "富山"), "Ishikawa": ("chubu/ishikawa/", "石川"),
    "Fukui": ("chubu/fukui/", "福井"),
    "Osaka": ("kinki/osaka/", "大阪"), "Hyogo": ("kinki/hyogo/", "兵庫"),
    "Kyoto": ("kinki/kyoto/", "京都"), "Shiga": ("kinki/shiga/", "滋賀"),
    "Nara": ("kinki/nara/", "奈良"), "Wakayama": ("kinki/wakayama/", "和歌山"),
    "Mie": ("kinki/mie/", "三重"),
    "Hiroshima": ("chugoku/hiroshima/", "広島"), "Okayama": ("chugoku/okayama/", "岡山"),
    "Yamaguchi": ("chugoku/yamaguchi/", "山口"), "Shimane": ("chugoku/shimane/", "島根"),
    "Tottori": ("chugoku/tottori/", "鳥取"),
    "Kagawa": ("shikoku/kagawa/", "香川"), "Tokushima": ("shikoku/tokushima/", "徳島"),
    "Ehime": ("shikoku/ehime/", "愛媛"), "Kochi": ("shikoku/kouchi/", "高知"),
    "Fukuoka": ("kyushu/fukuoka/", "福岡"), "Saga": ("kyushu/saga/", "佐賀"),
    "Nagasaki": ("kyushu/nagasaki/", "長崎"), "Oita": ("kyushu/oita/", "大分"),
    "Kumamoto": ("kyushu/kumamoto/", "熊本"), "Miyazaki": ("kyushu/miyazaki/", "宮崎"),
    "Kagoshima": ("kyushu/kagoshima/", "鹿児島"),
    "Okinawa": ("okinawa/", "沖縄"),
}

def _lc_resolve():
    """Trả về ('tokyo_center', None) | ('pref', tên tỉnh) | ('japan', None)."""
    lat, lon = st.session_state.lat, st.session_state.lon
    nm = st.session_state.location_name
    if nm in LOCATION_DATABASE:
        pref = nm.rsplit(",", 1)[-1].strip()
        return ("pref", pref) if pref in _LC_PREF else ("japan", None)
    if _haversine_km(lat, lon, 35.6895, 139.6917) <= 25:
        return ("tokyo_center", None)
    best_n, best_d = None, 1e9
    for n, (la, lo) in LOCATION_DATABASE.items():
        d = _haversine_km(lat, lon, la, lo)
        if d < best_d:
            best_n, best_d = n, d
    if best_n and best_d <= 60:
        pref = best_n.rsplit(",", 1)[-1].strip()
        if pref in _LC_PREF:
            return ("pref", pref)
    return ("japan", None)

# ── helpers: lấy danh sách camera của tỉnh, ảnh mới nhất, toạ độ khu vực ──────────
import html as _lc_html_mod
_LC_UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
          "Accept-Language": "ja,en;q=0.8"}
_LC_PREF_PREFIX = re.compile(r"^(東京都|北海道|(?:京都|大阪)府|[^\s市区町村]{2,3}県)")

def _lc_pref_full(pref_en):
    jp = _LC_PREF[pref_en][1]
    return {"Tokyo": "東京都", "Hokkaido": "北海道", "Osaka": "大阪府", "Kyoto": "京都府"}.get(pref_en, jp + "県")

def _lc_muni(name):
    """'八王子市別所' -> '八王子市'; '港区港南' -> '港区'; '東京タワー' -> None."""
    n = _LC_PREF_PREFIX.sub("", name.strip())
    m = re.match(r"^(.+?[市区町村])", n)
    return m.group(1) if m else None

@st.cache_data(ttl=21600, show_spinner=False)
def _lc_pref_cameras(path):
    """[(camera_id, name, page_path)] đọc từ trang camera của 1 tỉnh. Lỗi -> []."""
    try:
        r = requests.get(_LC_BASE + path, headers=_LC_UA, timeout=10)
        r.raise_for_status()
        txt = r.text
    except Exception:
        return []
    out, seen = [], set()
    for m in re.finditer(
            r'href="(?:https://weathernews\.jp)?(/onebox/livecam/[a-z]+/[a-z]+/((?=[^/"]*\d)[0-9A-Za-z]{9,12}))/?"[^>]*>(.*?)</a>',
            txt, re.S):
        cid = m.group(2)
        if cid in seen:
            continue
        name = re.sub(r"<[^>]+>", " ", m.group(3))
        name = _lc_html_mod.unescape(re.sub(r"\s+", " ", name)).strip()
        name = re.sub(r"\s*\d{1,2}/\d{1,2}\s+\d{1,2}:\d{2}$", "", name)
        if not name:
            continue
        seen.add(cid)
        out.append((cid, name, m.group(1) + "/"))
    return out

@st.cache_data(ttl=2592000, show_spinner=False)
def _lc_geocode_munis(pref_full, munis):
    """{市区町村: (lat, lon)} qua API geocoder công khai của GSI (Viện Địa lý Nhật). Chạy song song
    bằng requests thuần (không đụng st.* trong thread), kết quả cache 30 ngày."""
    from concurrent.futures import ThreadPoolExecutor
    def one(mn):
        try:
            r = requests.get("https://msearch.gsi.go.jp/address-search/AddressSearch",
                             params={"q": pref_full + mn}, timeout=8)
            j = r.json()
            if j:
                lo, la = j[0]["geometry"]["coordinates"]
                return mn, (float(la), float(lo))
        except Exception:
            pass
        return mn, None
    with ThreadPoolExecutor(max_workers=8) as ex:
        return {k: v for k, v in ex.map(one, munis) if v}

@st.cache_data(ttl=60, show_spinner=False)
def _lc_latest_image(page_path):
    """(url ảnh 640px mới nhất, 'yyyymmddhhmmss' JST) từ trang camera. Lỗi -> (None, None)."""
    try:
        r = requests.get("https://weathernews.jp" + page_path, headers=_LC_UA, timeout=10)
        r.raise_for_status()
        txt = r.text.replace("\\/", "/")
        m = re.search(r"https://gvs\.weathernews\.jp/livecam/[0-9A-Za-z]+/640/(\d{14})\.(?:jpg|webp)", txt)
        if m:
            return m.group(0), m.group(1)
    except Exception:
        pass
    return None, None

def _lc_pick_nearest(pref, lat, lon):
    """-> (camera, km|None, khu vực|None) hoặc None nếu tỉnh không có danh sách camera đọc được."""
    cams = _lc_pref_cameras(_LC_PREF[pref][0])
    if not cams:
        return None
    by_muni = {}
    for c in cams:
        mn = _lc_muni(c[1])
        if mn:
            by_muni.setdefault(mn, []).append(c)
    coords = _lc_geocode_munis(_lc_pref_full(pref), tuple(sorted(by_muni))) if by_muni else {}
    best = None
    for mn, (la, lo) in coords.items():
        d = _haversine_km(lat, lon, la, lo)
        if best is None or d < best[0]:
            best = (d, mn)
    if best:
        return by_muni[best[1]][0], best[0], best[1]
    return cams[0], None, None

def _lc_ts_label(ts):
    # Timestamp trong tên file ảnh của Weathernews là UTC -> cộng 9h để ra giờ JST.
    try:
        return (datetime.strptime(ts, "%Y%m%d%H%M%S") + timedelta(hours=9)).strftime("%m/%d %H:%M JST")
    except Exception:
        return ""

def _cam_card_html(img_src, link, sub, title, stamp, btn_label, extra=""):
    """Thẻ camera dùng chung cho Sky & Road: cùng khung, ảnh 16:9 full-width, cùng bố cục chú thích."""
    shot = ""
    if img_src:
        shot = (f'<div>'
                f'<img src="{img_src}" referrerpolicy="no-referrer" '
                f'alt="Camera image unavailable — open the source page" '
                f'style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;'
                f'display:block;margin-bottom:10px;background:#1e293b;"></div>')
    return (f'<div style="{_lc_card}">{shot}'
            f'<div style="color:#94a3b8;font-size:12px;margin-bottom:4px;min-height:34px;line-height:17px;">{sub}</div>'
            f'<div style="color:#e2e8f0;font-size:15px;font-weight:700;margin-bottom:8px;">'
            f'{_lc_html_mod.escape(title)}<span style="color:#64748b;font-weight:500;'
            f'font-size:12px;"> · {stamp}</span></div>'
            f'{extra}</div>')

_CAM_H = 595   # chiều cao iframe của thẻ camera (ảnh tối đa 420px + chú thích)

_CAM_DOC_TMPL = r"""<!--ANIM--><!DOCTYPE html><html><head><meta charset="utf-8">
<style>
html,body{margin:0;padding:0;height:100%;background:transparent;font-family:sans-serif;overflow:hidden;}
.card{box-sizing:border-box;background:rgba(15,23,42,.35);border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:6px;height:100vh;display:flex;flex-direction:column;}
.shot{position:relative;flex:1;min-height:0;}
.shot>div:not(.sub){height:100%;}
.shot img{width:100%;height:100%;object-fit:cover;border-radius:10px;display:block;background:#1e293b;}
.ctl{position:absolute;right:8px;bottom:8px;display:flex;gap:6px;align-items:center;}
.ctl{display:none !important;}
.pp{background:rgba(15,23,42,.78);color:#e2e8f0;border:1px solid #475569;border-radius:8px;font-size:12px;padding:4px 10px;cursor:pointer;}
.cnt{background:rgba(15,23,42,.78);color:#cbd5e1;border-radius:8px;font-size:11px;padding:4px 8px;}
.bar{height:3px;background:rgba(255,255,255,.12);border-radius:2px;margin:5px 0 0;overflow:hidden;flex:none;}
.bar>i{display:block;height:100%;width:0;background:#fb923c;}
.sub{display:block;position:absolute;top:12px;left:14px;right:14px;z-index:3;pointer-events:none;font-size:10.5px;color:rgba(255,255,255,.92);text-shadow:0 0 3px rgba(0,0,0,.95),0 1px 2px rgba(0,0,0,.9);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.ttl{display:none;}
.ttl span{display:none;}
</style></head><body>
<div class="card">
  <div class="shot"><div class="sub">__SUB__</div><div><img id="im" referrerpolicy="no-referrer" alt="Camera image unavailable"></div>
    <div class="ctl" id="ctl" style="display:none"><span id="cnt" style="display:none"></span><button class="pp" id="pp" type="button">❚❚</button></div></div>
  <div class="bar"><i id="bar"></i></div>
  
  <div class="ttl">__TITLE__<span> · <b id="st" style="font-weight:500">__STAMP__</b></span></div>
  __EXTRA__
</div>
<script>
(function(){
var CFG=__CFG__;
var img=document.getElementById('im'),st=document.getElementById('st'),pp=document.getElementById('pp'),
    bar=document.getElementById('bar'),cnt=document.getElementById('cnt'),ctl=document.getElementById('ctl');
var frames=[],idx=0,timer=null,playing=false;
// Nhãn thời gian: "● LIVE · 4 min ago" (tính theo đồng hồ trình duyệt, tự cập nhật) thay cho giờ tuyệt đối.
function age(e,last){var m=Math.max(0,Math.round((Date.now()-e)/60000));
  var t=m<1?'just now':(m<60?m+' min ago':Math.floor(m/60)+' h '+(m%60)+' min ago');
  if(!last)return {t:t,c:''};
  return m<20?{t:'● LIVE · '+t,c:'#4ade80'}:{t:'⚠ '+t,c:'#fbbf24'};}
function label(i){var f=frames[i];if(f.e==null){st.style.color='';return f.l;}
  var r=age(f.e,i===frames.length-1);st.style.color=r.c;return r.t;}
setInterval(function(){if(frames.length)st.textContent=label(idx);},20000);
function show(i){idx=i;img.src=frames[i].s;st.textContent=label(i);
  bar.style.width=((i+1)/frames.length*100)+'%';cnt.textContent=(i+1)+'/'+frames.length;}
function tick(){var n=(idx+1)%frames.length;show(n);timer=setTimeout(tick,n===frames.length-1?1600:450);}
function play(){playing=true;pp.textContent='❚❚';clearTimeout(timer);timer=setTimeout(tick,450);}
function pause(){playing=false;pp.textContent='▶';clearTimeout(timer);}
pp.onclick=function(e){e.preventDefault();playing?pause():play();};
function start(fr){
  frames=fr; if(!frames.length)return;
  if(frames.length<2){show(0);bar.style.width='100%';return;}
  ctl.style.display='flex'; show(0); play();
}
function p2(n){return (n<10?'0':'')+n;}
function toTs(ms){var d=new Date(ms);return ''+d.getUTCFullYear()+p2(d.getUTCMonth()+1)+p2(d.getUTCDate())+p2(d.getUTCHours())+p2(d.getUTCMinutes())+p2(d.getUTCSeconds());}
function parse(t){return Date.UTC(+t.slice(0,4),+t.slice(4,6)-1,+t.slice(6,8),+t.slice(8,10),+t.slice(10,12),+t.slice(12,14));}
if(CFG.mode==='static'){ start(CFG.frames); }
else{
  // Weathernews: ảnh đặt tên theo thời điểm chụp (JST). Hiện ảnh mới nhất ngay, rồi dò ngược từng phút
  // trong trình duyệt; ảnh nào tồn tại thì đưa vào vòng lặp.
  var A=parse(CFG.anchor),total=CFG.minutes+1,done=0,hits=[],fin=false;
  // Tự nhận biết mốc giờ trong tên file: nếu là UTC thì "tuổi" ảnh ~0-60 phút; nếu lệch ~-9h
  // nghĩa là mốc đó là giờ JST (không phải UTC) → trừ 9h cho đúng.
  var OFF=0,d0=Date.now()-A; if(d0<-4*3600000&&d0>-14*3600000)OFF=-9*3600000;
  img.src=CFG.base+CFG.anchor+'.'+CFG.ext;
  var r0=age(A+OFF,true); st.textContent=r0.t; st.style.color=r0.c;
  function finish(){
    if(fin)return; fin=true;
    hits.sort(function(a,b){return a.t<b.t?-1:1;});
    start(hits.slice(-CFG.max).map(function(h){return {s:h.s,e:parse(h.t)+OFF};}));
  }
  for(var k=0;k<=CFG.minutes;k++){
    (function(t){
      var im=new Image(); im.referrerPolicy='no-referrer';
      var url=CFG.base+t+'.'+CFG.ext;
      im.onload=function(){hits.push({t:t,s:url});if(++done===total)finish();};
      im.onerror=function(){if(++done===total)finish();};
      im.src=url;
    })(toTs(A-k*60000));
  }
  setTimeout(finish,9000);
}
})();
</script></body></html>"""

def _cam_anim_doc(cfg, link, sub, title, stamp, btn_label, extra=""):
    """Thẻ camera có animation (HTML đầy đủ cho components.html). cfg: static(frames) hoặc probe(Weathernews)."""
    import json as _json
    doc = _CAM_DOC_TMPL
    for k, v in (("__CFG__", _json.dumps(cfg).replace("</", "<\\/")), ("__LCBTN__", _lc_btn),
                 ("__LINK__", link), ("__SUB__", sub), ("__TITLE__", _lc_html_mod.escape(title)),
                 ("__STAMP__", stamp), ("__BTNLABEL__", btn_label), ("__EXTRA__", extra)):
        doc = doc.replace(k, v)
    return doc

def _is_mobile_ua():
    try:
        _ua = (st.context.headers.get("User-Agent") or "").lower()
    except Exception:
        return False
    return ("iphone" in _ua) or ("android" in _ua and "mobile" in _ua)

_CAM_FIX_H = 232   # cùng chiều cao cho cả tab Sky và Road

def _cam_show(content, kind="sky"):
    if isinstance(content, str) and content.startswith("<!--ANIM-->"):
        # Streamlit mới: st.iframe tự đo chiều cao nội dung (hết khoảng trống trên màn hình nhỏ)
        if hasattr(st, "iframe"):
            try:
                st.iframe(content, height=_CAM_FIX_H)
                return
            except Exception:
                pass
        # Streamlit cũ: chiều cao cố định, ngắn hơn trên điện thoại (ảnh hẹp → thẻ thấp hơn)
        _h = (340 if kind == "sky" else 390) if _is_mobile_ua() else _CAM_H
        _lc_components.html(content, height=_CAM_FIX_H)
    else:
        st.markdown(content, unsafe_allow_html=True)

def _lc_card_html(cam_name, page_path, sub, img_url, ts):
    link = "https://weathernews.jp" + page_path
    m = re.search(r"/livecam/([0-9A-Za-z]+)/640/(\d{14})\.(jpg|webp)", img_url or "")
    if m:
        cfg = {"mode": "probe", "base": img_url[:img_url.rindex("/") + 1], "ext": m.group(3),
               "anchor": m.group(2), "minutes": 50, "max": 10}
    else:
        cfg = {"mode": "static", "frames": [{"s": img_url, "l": _lc_ts_label(ts)}]}
    return _cam_anim_doc(cfg, link, sub, cam_name, "" if cfg["mode"] == "probe" else (_lc_ts_label(ts) if ts else ""), "Open on Weathernews ↗")

_lc_kind, _lc_pref = _lc_resolve()
_lc_card = ("background:rgba(15,23,42,.35);border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:8px 10px;"
            "font-family:sans-serif;")
_lc_btn = ("display:inline-block;background:#3b82f6;color:#fff;text-decoration:none;"
           "font-weight:700;font-size:13px;padding:7px 14px;border-radius:8px;")
from contextlib import nullcontext as _nullctx
_CAM_REFRESH_SEC = 120   # camera tự cập nhật mỗi 2 phút (Weathernews ~5 phút/ảnh, MLIT ~10 phút/ảnh)

def _cam_spinner(msg):
    # chỉ hiện spinner ở lần tải đầu; các lần tự refresh chạy ngầm cho đỡ nháy
    if st.session_state.get("_cam_loaded"):
        return _nullctx()
    return st.spinner(msg)

def _cam_fragment(fn):
    frag = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", None)
    if frag is None:          # Streamlit cũ: không tự refresh được
        return fn
    try:
        return frag(run_every=_CAM_REFRESH_SEC)(fn)
    except TypeError:
        return frag(fn)

def _lc_build_sky():
    _lc_out = None
    try:
        with _nullctx():
            if _lc_kind == "tokyo_center":
                if "_lc_tokyo_pick" not in st.session_state:
                    st.session_state._lc_tokyo_pick = random.choice(_LC_TOKYO_CENTER)[0]
                _pick = next((c for c in _LC_TOKYO_CENTER if c[0] == st.session_state._lc_tokyo_pick),
                             _LC_TOKYO_CENTER[0])
                _pp = f"/onebox/livecam/kanto/tokyo/{_pick[0]}/"
                _iu, _ts = _lc_latest_image(_pp)
                if _iu:
                    _lc_out = _lc_card_html(_pick[1], _pp, "Central Tokyo · random camera", _iu, _ts)
            elif _lc_kind == "pref":
                _near = _lc_pick_nearest(_lc_pref, st.session_state.lat, st.session_state.lon)
                if _near:
                    _cam, _km, _area = _near
                    _iu, _ts = _lc_latest_image(_cam[2])
                    if _iu:
                        _where = ("📷 " + f"{_area} (~{_km:.0f} km from "
                                  f"{_disp_name(st.session_state.location_name)})") if _area else \
                                 f"{_lc_pref} · camera in the same prefecture"
                        _lc_out = _lc_card_html(_cam[1], _cam[2], _where, _iu, _ts)
    except Exception:
        _lc_out = None

    if _lc_out is None:   # không đọc được ảnh -> quay về thẻ link như trước
        if _lc_kind == "tokyo_center":
            _fb_path, _fb_txt = "kanto/tokyo/", "Tokyo live cameras"
        elif _lc_kind == "pref":
            _fb_path, _fb_txt = _LC_PREF[_lc_pref][0], f"{_lc_pref} ({_LC_PREF[_lc_pref][1]}) live cameras"
        else:
            _fb_path, _fb_txt = "", "All-Japan live cameras"
        _lc_out = (f'<div style="{_lc_card}">'
                   f'<div style="color:#94a3b8;font-size:12px;margin-bottom:6px;">'
                   f'Could not load a camera image here — open it on Weathernews</div>'
                   f'<div style="color:#e2e8f0;font-size:15px;font-weight:700;margin-bottom:10px;">{_fb_txt}</div>'
                   f'<a href="{_LC_BASE}{_fb_path}" target="_blank" rel="noopener" style="{_lc_btn}">'
                   f'Open ↗</a></div>')
    return _lc_out

# ── Bên phải: camera đường bộ MLIT (道路情報提供システム) — 1 camera gần nhất ──────────
# Lấy từ trang danh sách tĩnh /roadinfo/sp/spImageList_<mã vùng>_1.html (HTML thường, không cần JS).
# Mỗi camera có ảnh .../doro_gazo/pc/<yyyymmddhhmmss JST>/s_<id>.jpeg + tên (vd 札幌市小野幌).
# Danh sách không có toạ độ -> lấy tên 市区町村 trong tên camera, geocode bằng GSI rồi chọn gần nhất.
# MLIT ghi "各画像への直リンクはご遠慮ください" -> tải ảnh phía server (cache 5 phút), không hotlink.
import streamlit.components.v1 as _lc_components
import base64 as _rd_b64
from urllib.parse import urljoin as _rd_urljoin

_RD_BASE   = "https://www.road-info-prvs.mlit.go.jp/roadinfo/"
_RD_LIST   = _RD_BASE + "sp/spImageList_{code}_1.html"
_RD_DETAIL = _RD_BASE + "sp/spImageDetail_{cid}.html"
# tỉnh -> các mã vùng cần đọc. CHỈ 81 (Hokkaido), 82 (Tohoku), 90 (Okinawa) đã xác nhận;
# 83–89 là suy luận theo thứ tự các Cục — hãy mở thử spImageList_83_1.html... để kiểm tra.
_RD_REGION = {}
for _p in ("Hokkaido",):
    _RD_REGION[_p] = ("81",)
for _p in ("Aomori", "Iwate", "Akita", "Miyagi", "Yamagata", "Fukushima"):
    _RD_REGION[_p] = ("82",)
for _p in ("Tokyo", "Kanagawa", "Saitama", "Chiba", "Ibaraki", "Tochigi", "Gunma"):
    _RD_REGION[_p] = ("83",)
for _p in ("Niigata", "Toyama", "Ishikawa"):
    _RD_REGION[_p] = ("84",)
for _p in ("Shizuoka", "Aichi", "Gifu"):
    _RD_REGION[_p] = ("85",)
for _p in ("Osaka", "Hyogo", "Kyoto", "Shiga", "Nara", "Wakayama"):
    _RD_REGION[_p] = ("86",)
for _p in ("Hiroshima", "Okayama", "Yamaguchi", "Shimane", "Tottori"):
    _RD_REGION[_p] = ("87",)
for _p in ("Kagawa", "Tokushima", "Ehime", "Kochi"):
    _RD_REGION[_p] = ("88",)
for _p in ("Fukuoka", "Saga", "Nagasaki", "Oita", "Kumamoto", "Miyazaki", "Kagoshima"):
    _RD_REGION[_p] = ("89",)
_RD_REGION["Okinawa"] = ("90",)
_RD_REGION.update({"Yamanashi": ("83", "85"), "Nagano": ("83", "84", "85"),
                   "Fukui": ("84", "86"), "Mie": ("85", "86")})
_rd_diag = ""
_rd_dbg = ""
_RD_MAX_KM = 35   #xa hơn mức này thì coi như không có camera gần -> quay về bản đồ

_RD_IMG_RE = re.compile(
    r'<img[^>]+src="([^"]*?doro_gazo/pc/(\d{14})/s_([0-9A-Za-z]+)\.(?:jpe?g|png))"[^>]*>(.*?)(?=<img|\Z)',
    re.S | re.I)

@st.cache_data(ttl=120, show_spinner=False)
def _rd_list(code):
    """[(camera_id, tên, url ảnh nhỏ, 'yyyymmddhhmmss' JST)] của 1 vùng, gộp các trang _1.._8 (tải song song). Lỗi -> []."""
    from concurrent.futures import ThreadPoolExecutor
    def page(n):
        url = _RD_LIST.format(code=code).replace("_1.html", f"_{n}.html")
        try:
            r = requests.get(url, headers=_LC_UA, timeout=12)
            r.raise_for_status()
            return url, r.content.decode("utf-8", errors="replace")
        except Exception:
            return url, ""
    with ThreadPoolExecutor(max_workers=8) as ex:
        pages = list(ex.map(page, range(1, 9)))
    out, seen = [], set()
    for url, txt in pages:
        for m in _RD_IMG_RE.finditer(txt):
            src, ts, cid, tail = m.groups()
            if cid in seen:
                continue
            lines = [re.sub(r"\s+", " ", x).strip()
                     for x in _lc_html_mod.unescape(re.sub(r"<[^>]+>", "\n", tail)).split("\n")]
            lines = [x for x in lines if x]
            if not lines or re.match(r"^\d{4}/", lines[0]):
                continue
            seen.add(cid)
            out.append((cid, lines[0], _rd_urljoin(url, src), ts))
    return out

@st.cache_data(ttl=2592000, show_spinner=False)
def _rd_geocode(queries):
    """{truy vấn: [(lat, lon, 'tỉnh+địa chỉ'), ...]} qua GSI (giữ thứ tự độ liên quan GSI trả về)."""
    from concurrent.futures import ThreadPoolExecutor
    def one(q):
        try:
            j = requests.get("https://msearch.gsi.go.jp/address-search/AddressSearch",
                             params={"q": q}, timeout=8).json()
            pts = [(float(g["geometry"]["coordinates"][1]), float(g["geometry"]["coordinates"][0]),
                    str((g.get("properties") or {}).get("title", ""))) for g in j[:10]]
            return q, pts
        except Exception:
            return q, []
    with ThreadPoolExecutor(max_workers=8) as ex:
        return {k: v for k, v in ex.map(one, queries) if v}

# Tỉnh (tiếng Nhật) thuộc mỗi vùng mã MLIT — dùng để loại các địa danh trùng tên ở vùng khác
_RD_REGION_JA = {
    "81": ("北海道",),
    "82": ("青森県", "岩手県", "秋田県", "宮城県", "山形県", "福島県"),
    "83": ("東京都", "神奈川県", "埼玉県", "千葉県", "茨城県", "栃木県", "群馬県", "山梨県", "長野県"),
    "84": ("新潟県", "富山県", "石川県", "福井県", "長野県"),
    "85": ("静岡県", "愛知県", "岐阜県", "三重県", "長野県", "山梨県"),
    "86": ("大阪府", "兵庫県", "京都府", "滋賀県", "奈良県", "和歌山県", "三重県", "福井県"),
    "87": ("広島県", "岡山県", "山口県", "島根県", "鳥取県"),
    "88": ("香川県", "徳島県", "愛媛県", "高知県"),
    "89": ("福岡県", "佐賀県", "長崎県", "大分県", "熊本県", "宮崎県", "鹿児島県"),
    "90": ("沖縄県",),
}
# Nếu thấy camera đặt sai chỗ: thêm vào đây  "đoạn đầu tên camera": (vĩ độ, kinh độ)
_RD_COORD_OVERRIDE = {
    "上野原": (35.622, 139.108),     # 上野原 (Yamanashi), quốc lộ 20
}
_RD_PREF_RE = re.compile(r"^(北海道|東京都|京都府|大阪府|.{2,3}県)")

def _rd_query(name):
    """Khoá geocode cho 1 camera: 市区町村 nếu có; không thì dùng chính tên camera (đã làm sạch)."""
    mn = _lc_muni(name)
    if mn:
        return mn
    q = re.sub(r"[\(（].*?[\)）]", "", name)                 # bỏ '(仁木側)'
    q = re.sub(r"(TN|ST|トンネル.*|カメラ\d*|\d+)$", "", q.strip())  # bỏ hậu tố TN / số
    return q.strip() or None

def _rd_clean(name):
    q = re.sub(r"[\(（].*?[\)）]", "", name)
    q = re.sub(r"(TN|ST|トンネル.*|カメラ\d*|\d+)$", "", q.strip())
    return q.strip()

def _rd_variants(name):
    """Các truy vấn geocode bổ sung (cụ thể nhất trước) để phân biệt địa danh trùng tên.
    vd '信濃町野尻貫の木' -> ['信濃町野尻貫の木', '信濃町野尻貫', '信濃町野尻']; '扇町屋南' -> ['扇町屋']."""
    base = _rd_clean(_lc_muni(name) and _LC_PREF_PREFIX.sub("", name.strip()) or name)
    mn = _lc_muni(name)
    out = []
    if mn:
        for ln in (len(base), len(mn) + 3, len(mn) + 2, len(mn) + 1):
            v = base[:ln]
            if len(v) > len(mn) and v not in out:
                out.append(v)
    else:
        for ln in range(len(base) - 1, 2, -1):
            v = base[:ln]
            if v not in out:
                out.append(v)
            if len(out) >= 3:
                break
    return out

def _rd_fetch_img_impl(url):
    """(bytes, mime) hoặc (None, None). Thử bản lớn (bỏ 's_') trước, rồi bản nhỏ."""
    for u in (url.replace("/s_", "/", 1), url):
        try:
            r = requests.get(u, headers={**_LC_UA, "Referer": _RD_BASE}, timeout=12)
            ct = r.headers.get("Content-Type", "").split(";")[0]
            if r.status_code == 200 and ct.startswith("image"):
                return r.content, ct
        except Exception:
            pass
    return None, None

@st.cache_data(ttl=120, show_spinner=False)
def _rd_fetch_img(url):
    return _rd_fetch_img_impl(url)

def _rd_compress(b, mime):
    """Thu nhỏ ≤800px, JPEG q72 để nhúng nhiều khung vào animation mà vẫn nhẹ."""
    try:
        import io
        from PIL import Image as _PILImage
        im = _PILImage.open(io.BytesIO(b)).convert("RGB")
        im.thumbnail((800, 800))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=72, optimize=True)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return b, mime

@st.cache_resource
def _rd_frame_store():
    return {}

def _rd_get_frames(urls):
    """Tải song song (thread thuần requests) các khung chưa có; ảnh cũ không đổi nên giữ lại.
    Khung không tồn tại/ lỗi được thử lại sau 10 phút."""
    import time as _t
    from concurrent.futures import ThreadPoolExecutor
    store = _rd_frame_store()
    now = _t.time()
    todo = [u for u in urls if u not in store or (store[u][1] is None and now - store[u][0] > 600)]
    def one(u):
        b, mime = _rd_fetch_img_impl(u)
        return u, (_rd_compress(b, mime) if b else None)
    if todo:
        with ThreadPoolExecutor(max_workers=5) as ex:
            for u, res in ex.map(one, todo):
                store[u] = (now, res)
        if len(store) > 200:
            for k in sorted(store, key=lambda x: store[x][0])[:60]:
                store.pop(k, None)
    return [store[u][1] if u in store else None for u in urls]

def _rd_frames(cam, b, mime, back=5):
    """Danh sách khung (cũ -> mới) cho animation: cam[3] là thư mục thời gian (mỗi 10 phút, JST)."""
    ts = cam[3]
    def lab(t):
        return f"{t[4:6]}/{t[6:8]} {t[8:10]}:{t[10:12]} JST"
    def ems(t):   # mốc thời gian (JST) -> epoch ms, để trình duyệt tính "X min ago"
        try:
            return int(datetime.strptime(t, "%Y%m%d%H%M%S").replace(
                tzinfo=timezone(timedelta(hours=9))).timestamp() * 1000)
        except Exception:
            return None
    def uri(res):
        return f"data:{res[1]};base64,{_rd_b64.b64encode(res[0]).decode()}"
    stamps, urls = [], []
    try:
        t0 = datetime.strptime(ts, "%Y%m%d%H%M%S")
        for k in range(back, 0, -1):
            tk = (t0 - timedelta(minutes=10 * k)).strftime("%Y%m%d%H%M%S")
            stamps.append(tk); urls.append(cam[2].replace(ts, tk))
    except Exception:
        pass
    store = _rd_frame_store()
    if cam[2] not in store or store[cam[2]][1] is None:     # khung mới nhất: dùng ảnh đã tải sẵn
        import time as _t
        store[cam[2]] = (_t.time(), _rd_compress(b, mime))
    res = _rd_get_frames(urls)
    frames = [{"s": uri(r), "l": lab(t), "e": ems(t)} for t, r in zip(stamps, res) if r]
    frames.append({"s": uri(store[cam[2]][1]), "l": lab(ts), "e": ems(ts)})
    return frames

def _rd_nearest(pref, lat, lon, top=5):
    """Tối đa `top` camera gần nhất: [(km, (id, tên, url, ts), khoá-vị-trí)]. Ghi lý do vào _rd_diag."""
    global _rd_diag, _rd_dbg
    cams = []
    codes = _RD_REGION.get(pref, ())
    if codes:
        from concurrent.futures import ThreadPoolExecutor
        from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
        _ctx = get_script_run_ctx()
        with ThreadPoolExecutor(max_workers=len(codes),
                                initializer=lambda: add_script_run_ctx(ctx=_ctx)) as ex:
            for part in ex.map(_rd_list, codes):
                cams += part
    if not cams:
        _rd_diag = (f"Could not load the MLIT road-camera list (region code {', '.join(codes) or '?'}).  \n"
                    f"MLIT道路カメラの一覧を取得できませんでした（地域コード {', '.join(codes) or '?'}）。")
        return []
    allowed = tuple(sorted({x for c in codes for x in _RD_REGION_JA.get(c, ())}))
    keys = tuple(sorted({q for q in (_rd_query(c[1]) for c in cams) if q}))
    geo = _rd_geocode(keys) if keys else {}

    def in_region(title):
        m = _RD_PREF_RE.match(title or "")
        return (not m) or (not allowed) or (m.group(1) in allowed)

    user_ja = _lc_pref_full(pref) if pref in _LC_PREF else ""   # vd 'Kanagawa' -> '神奈川県'

    def pref_of(title):
        m = _RD_PREF_RE.match(title or "")
        return m.group(1) if m else ""

    def norm(t):
        return (t or "").replace("大字", "")

    def strict_of(q, cands):
        # tiêu đề GSI phải thật sự chứa chuỗi đã tìm (loại kết quả "mờ" như 神奈川区扇町 cho '扇町屋南')
        return [x for x in cands if q and q in norm(x[2])]

    def base_cands(q, g):
        return strict_of(q, [x for x in (g.get(q) or []) if in_region(x[2])])

    # Vòng 1: những camera mà truy vấn gốc còn mơ hồ (trùng tên ở nhiều tỉnh) hoặc không khớp → geocode thêm truy vấn dài hơn/ngắn hơn
    extras = set()
    for c in cams:
        q = _rd_query(c[1])
        S = base_cands(q, geo)
        if not S or len({pref_of(x[2]) for x in S}) > 1:
            extras.update(_rd_variants(c[1]))
    geo_all = dict(geo)
    if extras:
        geo_all.update(_rd_geocode(tuple(sorted(extras))))

    def resolve(c):
        """(lat, lon, tiêu đề, khoá) hoặc None nếu không xác định chắc chắn được vị trí camera."""
        q = _rd_query(c[1])
        has_muni = bool(_lc_muni(c[1]))
        S = base_cands(q, geo_all)
        if not S or len({pref_of(x[2]) for x in S}) > 1:
            for q2 in _rd_variants(c[1]):             # thử từ chuỗi dài/cụ thể nhất → ngắn dần
                S2 = base_cands(q2, geo_all)
                if S2 and len({pref_of(x[2]) for x in S2}) == 1:
                    S, q = S2, q2
                    break
        if not S:
            return None
        if len({pref_of(x[2]) for x in S}) > 1:        # vẫn trùng tên ở nhiều tỉnh → bỏ, tránh gắn nhầm tỉnh
            return None
        if has_muni:
            la, lo, tt = min(S, key=lambda x: _haversine_km(lat, lon, x[0], x[1]))
        else:
            la, lo, tt = S[0]
        return la, lo, tt, q

    ranked = []
    unresolved = []
    for c in cams:
        ov = next((v for k, v in _RD_COORD_OVERRIDE.items() if c[1].startswith(k)), None)
        if ov:
            ranked.append((_haversine_km(lat, lon, ov[0], ov[1]), c, "override"))
            continue
        res = resolve(c)
        if not res:
            unresolved.append(c[1])
            continue
        la, lo, tt, q = res
        d = _haversine_km(lat, lon, la, lo)
        # địa danh nằm ở tỉnh khác chỉ được chấp nhận nếu rất gần (camera sát ranh giới tỉnh)
        if pref_of(tt) != user_ja and d > 25:
            continue
        ranked.append((d, c, f"{q} → {tt}"))
    ranked.sort(key=lambda x: x[0])
    # Ưu tiên camera nằm đúng tỉnh của người dùng (nếu có camera như vậy trong phạm vi cho phép)
    if user_ja:
        _same = [r for r in ranked if ("→ " + user_ja) in r[2]]
        if _same and _same[0][0] <= _RD_MAX_KM:
            ranked = _same + [r for r in ranked if r not in _same]
    if not ranked:
        _rd_diag = (f"Loaded {len(cams)} cameras, but none could be located on the map.  \n"
                    f"{len(cams)}台のカメラを取得しましたが、位置を特定できませんでした。")
    elif ranked[0][0] > _RD_MAX_KM:
        _rd_diag = (f"Nearest camera: {ranked[0][1][1]} (~{ranked[0][0]:.0f} km) — farther than {_RD_MAX_KM} km, "
                    f"so no road camera is shown.  \n"
                    f"最寄りのカメラ: {ranked[0][1][1]}（約{ranked[0][0]:.0f} km）— {_RD_MAX_KM} kmより遠いため、表示しません。")
    try:
        from collections import Counter as _C
        _pc = _C(re.sub(r"^(北海道|東京都|京都府|大阪府|.{2,3}県).*$", r"\1", r[2].split("→ ", 1)[-1]) for r in ranked)
        _rd_dbg = (f"user pref={pref} ({user_ja}) | region codes={codes} | cameras in list={len(cams)} | "
                   f"resolved={len(ranked)} | unresolved={len(unresolved)}\n"
                   f"resolved by prefecture: {dict(_pc)}\n"
                   f"top5: " + " | ".join(f"{r[1][1]} ~{r[0]:.0f}km [{r[2]}]" for r in ranked[:5]) + "\n"
                   f"all camera names (first 80): " + ", ".join(c[1] for c in cams[:80]) + "\n"
                   f"unresolved (first 40): " + ", ".join(unresolved[:40]))
    except Exception as _e:
        _rd_dbg = f"debug error: {_e}"
    return ranked[:top]

def _rd_build():
    _rd_pref = "Tokyo" if _lc_kind == "tokyo_center" else (_lc_pref if _lc_kind == "pref" else None)
    _rd = None   # (cam, km, muni, bytes, mime)
    try:
        if _rd_pref:
            with _nullctx():
                for _km, _cam, _mn in _rd_nearest(_rd_pref, st.session_state.lat, st.session_state.lon):
                    if _km > _RD_MAX_KM:
                        break
                    _b, _mime = _rd_fetch_img(_cam[2])
                    if _b:
                        _rd = (_cam, _km, _mn, _b, _mime)
                        break
    except Exception:
        _rd = None
    return _rd

@_cam_fragment
def _cam_render():
    # Sky camera và road camera tải SONG SONG (trước đây lần lượt)
    from concurrent.futures import ThreadPoolExecutor
    from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
    _ctx = get_script_run_ctx()
    with _cam_spinner("Loading cameras..."):
        with ThreadPoolExecutor(max_workers=2, initializer=lambda: add_script_run_ctx(ctx=_ctx)) as _ex:
            _f_sky = _ex.submit(_lc_build_sky)
            _f_road = _ex.submit(_rd_build)
            _sky_html, _rd = _f_sky.result(), _f_road.result()
    st.session_state._cam_loaded = True
    _road_url = (f"https://www.road-info-prvs.mlit.go.jp/roadinfo/pc/"
                 f"?ido={st.session_state.lat:.5f}&keido={st.session_state.lon:.5f}&page=30&zoom=10")
    _lc_lbl = "font-family:sans-serif;font-size:12px;font-weight:700;color:#94a3b8;margin-bottom:6px;"
    _cm = st.session_state.get("_cam_mode", "sky")
    def _cam_flip():
        st.session_state["_cam_mode"] = "road" if st.session_state.get("_cam_mode", "sky") == "sky" else "sky"
    st.button("▶" if _cm == "sky" else "◀", key="cam_toggle", on_click=_cam_flip,
              help="Sky camera → Road camera" if _cm == "sky" else "Road camera → Sky camera")
    if _cm == "sky":
        _cam_show(_sky_html)
    else:
        if _rd:
            _cam, _km, _mn, _b, _mime = _rd
            _detail = _RD_DETAIL.format(cid=_cam[0])
            _frames = _rd_frames(_cam, _b, _mime)
            _sub = (f"{_lc_html_mod.escape(_cam[1])} (~{_km:.0f} km from "
                    f"{_lc_html_mod.escape(_disp_name(st.session_state.location_name))})")
            _extra = ""   # đã bỏ link "Map ↗"
            _cam_show(_cam_anim_doc({"mode": "static", "frames": _frames}, _detail, _sub, _cam[1],
                                    "", "Open on MLIT ↗", _extra), kind="road")
        else:   # không lấy được camera gần -> quay về bản đồ như cũ
            if _rd_diag:
                st.caption(f"ℹ️ {_rd_diag}")
            else:
                st.caption("ℹ️ No road camera nearby. / 近くに道路カメラはありません。")

# ── JMA GPV (weather-gpv.info): 雨量・雲量 — khung cuối trang ─────────────────────────────────────
# Ảnh: {base}{prefix}{N}.{HH}Z{DD}{MON}{YYYY}.png  (N = 1..; HH = giờ UTC của thời điểm dự báo = giờ khởi đầu + N − 1)
# Server tải ảnh (http) rồi st.image → trang https không bị chặn mixed-content.
_GPV_MODELS = {
    "msm": {"label": "関東 39h", "title": "JMA MSM GPV · Kanto · Rain & Cloud (39h)",
            "base": "http://weather-gpv.info/msm/", "prefix": "msm_cp_kt_", "step_h": 3, "tries": 7, "frames": 40},
    "gsm": {"label": "東日本 264h", "title": "JMA GSM GPV · East Japan · Rain & Cloud (264h)",
            "base": "http://s3.weather-gpv.info/gsm/", "prefix": "gsm_cp_e_", "step_h": 12, "tries": 5, "frames": None},
    "gsmw": {"label": "西日本 264h", "title": "JMA GSM GPV · West Japan · Rain & Cloud (264h)",
             "base": "http://weather-gpv.info/gsm/", "prefix": "gsm_cp_w_", "step_h": 12, "tries": 5, "frames": None},
}
_GPV_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0 Safari/537.36",
                "Referer": "http://weather-gpv.info/"}
_GPV_MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
_GPV_GSM_CAP = 177        # 広域(264時間): N=1..133 cách 1h (+0..+132h), N=134..177 cách 3h (+135..+264h)

def _gpv_off(model, n):
    """Giờ dự báo (so với giờ khởi đầu) của khung n."""
    if model == "msm" or n <= 133:
        return n - 1
    return 3 * n - 267          # GSM: N=134 → +135h, ..., N=177 → +264h

def _gpv_n_from_hours(model, h):
    """Khung gần nhất với h giờ sau giờ khởi đầu."""
    if model == "msm" or h <= 132:
        return int(round(h)) + 1
    return int(round((h + 267) / 3.0))

def _gpv_url(model, init_utc, n):
    m = _GPV_MODELS[model]
    v = init_utc + timedelta(hours=_gpv_off(model, n))
    return f"{m['base']}{m['prefix']}{n}.{v:%H}Z{v:%d}{_GPV_MON[v.month - 1]}{v.year}.png"

import threading as _gthr
import time as _gtime
from concurrent.futures import ThreadPoolExecutor as _GPool

@st.cache_resource
def _gpv_runtime():
    """Trạng thái dùng chung giữa các lần chạy lại script và giữa các phiên: cache ảnh, hồ luồng nền, session HTTP."""
    return {"lock": _gthr.Lock(), "store": {}, "inflight": {}, "queued": set(),
            "pool": _GPool(max_workers=2),    # tải nền xa (18:00 các đêm, chế độ khác)
            "near": _GPool(max_workers=4),    # khung lân cận khi bấm ⬅️/➡️ — hồ riêng, không phải xếp hàng sau việc nền xa
            "tls": _gthr.local()}

_RT = _gpv_runtime()

def _gpv_cget(key):
    with _RT["lock"]:
        v = _RT["store"].get(key)
        if v and v[0] > _gtime.time():
            return v[1]
    return None

def _gpv_cset(key, val, ttl, max_items=220):
    with _RT["lock"]:
        s = _RT["store"]
        s[key] = (_gtime.time() + ttl, val)
        if len(s) > max_items:                                   # dọn mục hết hạn, rồi mục sắp hết hạn nhất
            now = _gtime.time()
            for k in [k for k, v in s.items() if v[0] <= now]:
                del s[k]
            for k in sorted(s, key=lambda k: s[k][0])[:max(0, len(s) - max_items + 40)]:
                del s[k]

def _gpv_forget_init(model):
    with _RT["lock"]:
        for k in [k for k in _RT["store"] if k[0] in ("i", "n") and k[1] == model]:
            del _RT["store"][k]

def _gpv_http():
    s = getattr(_RT["tls"], "s", None)
    if s is None:                                                # mỗi luồng 1 session → tái dùng kết nối (nhanh hơn)
        s = requests.Session()
        s.headers.update(_GPV_HEADERS)
        _RT["tls"].s = s
    return s

def _gpv_exists(model, init_utc, n):
    try:
        r = _gpv_http().get(_gpv_url(model, init_utc, n), timeout=6, stream=True)
        ok = (r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"))
        r.close()
        return ok
    except Exception:
        return False

def _gpv_find_max(exists, cap):
    """Khung lớn nhất tồn tại trong 1..cap (giả định các khung liên tục: có khung k thì có khung < k)."""
    if exists(cap):
        return cap
    lo, hi = 1, cap
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if exists(mid):
            lo = mid
        else:
            hi = mid
    return lo

def _gpv_latest_init(model):
    """Lần chạy mới nhất đã có ảnh (MSM mỗi 3h, GSM mỗi 12h; UTC). Dò SONG SONG các ứng viên, lấy cái mới nhất có ảnh."""
    k = ("i", model)
    v = _gpv_cget(k)
    if v is not None:
        return v or None
    m = _GPV_MODELS[model]
    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    base = now - timedelta(hours=now.hour % m["step_h"])
    cands = [base - timedelta(hours=m["step_h"] * i) for i in range(m["tries"])]
    with _GPool(max_workers=len(cands)) as ex:
        oks = list(ex.map(lambda c: _gpv_exists(model, c, 1), cands))
    iso = next((c.isoformat() for c, ok in zip(cands, oks) if ok), "")
    _gpv_cset(k, iso, 600 if iso else 60)
    return iso or None

def _gpv_nframes(model, init_iso):
    m = _GPV_MODELS[model]
    if m["frames"]:
        return m["frames"]
    k = ("n", model, init_iso)
    v = _gpv_cget(k)
    if v is not None:
        return v
    init = datetime.fromisoformat(init_iso)
    n = _gpv_find_max(lambda i: _gpv_exists(model, init, i), _GPV_GSM_CAP)
    _gpv_cset(k, n, 1800)
    return n

def _gpv_frame(model, init_iso, n):
    """PNG bytes của khung n (cache 30 phút, dùng chung mọi phiên). Mỗi khung chỉ 1 luồng tải; luồng khác chờ kết quả.
    "inflight" chỉ ghi khung ĐANG tải thật (không tính khung còn xếp hàng) → bấm tới khung đang xếp hàng là tải ngay."""
    k = ("f", model, init_iso, n)
    v = _gpv_cget(k)
    if v is not None:
        return v
    with _RT["lock"]:
        ev = _RT["inflight"].get(k)
        owner = ev is None
        if owner:
            ev = _RT["inflight"][k] = _gthr.Event()
    if not owner:                                   # đang được tải ở luồng khác → chờ, không tải trùng
        ev.wait(8)
        v = _gpv_cget(k)
        if v is not None:
            return v
    try:
        return _gpv_download(k, _gpv_url(model, datetime.fromisoformat(init_iso), n))
    finally:
        if owner:
            with _RT["lock"]:
                _RT["inflight"].pop(k, None)
            ev.set()

def _gpv_download(k, url):
    """Tải 1 ảnh. Lỗi tạm thời (5xx/429/timeout) → thử lại tối đa 3 lần."""
    last = None
    for attempt in range(3):
        try:
            r = _gpv_http().get(url, timeout=10)
            if r.status_code in (429, 500, 502, 503, 504):
                last = requests.HTTPError(f"HTTP {r.status_code}", response=r)
            else:
                r.raise_for_status()                              # 404/403... → không thử lại
                if not r.headers.get("Content-Type", "").startswith("image"):
                    raise ValueError("not an image")
                _gpv_cset(k, r.content, 1800)
                return r.content
        except (requests.ConnectionError, requests.Timeout) as e:
            last = e
        if attempt < 2:
            _gtime.sleep(0.4 * (attempt + 1))
    raise last

def _gpv_prefetch(model, init_iso, ns):
    """Nền: tải sẵn các khung lân cận để bấm ⬅️/➡️ hoặc kéo thanh trượt gần như tức thì."""
    for n in ns:
        k = ("f", model, init_iso, n)
        if _gpv_cget(k) is not None:
            continue
        with _RT["lock"]:
            if k in _RT["queued"] or k in _RT["inflight"]:
                continue
            _RT["queued"].add(k)
        def _job(model=model, init_iso=init_iso, n=n, k=k):
            try:
                _gpv_frame(model, init_iso, n)
            except Exception:
                pass
            finally:
                with _RT["lock"]:
                    _RT["queued"].discard(k)
        _RT["near"].submit(_job)

def _gpv_target_utc():
    """Thời điểm đích = 18:00 JST của đêm đang xem trên bảng kết quả (target_date), đổi sang UTC."""
    d = globals().get("target_date")
    if d is None:
        d = datetime.utcnow() + timedelta(hours=9)
    return datetime(d.year, d.month, d.day) + timedelta(hours=18 - 9)

def _gpv_pick(lat, lon, target_utc):
    """(chế độ, lần chạy) phù hợp: theo vùng của vị trí; nếu là Kanto nhưng thời điểm đích vượt 39h của MSM → East Japan (264h)."""
    mdl = _gpv_auto_model(lat, lon)
    if mdl == "msm":
        iso = _gpv_latest_init("msm")
        if iso and (target_utc - datetime.fromisoformat(iso)).total_seconds() / 3600.0 <= _GPV_MODELS["msm"]["frames"] - 1:
            return "msm", iso
        mdl = "gsm"
    return mdl, _gpv_latest_init(mdl)

def _gpv_frame_for(mdl, iso, target_utc):
    nmax = _gpv_nframes(mdl, iso)
    h = (target_utc - datetime.fromisoformat(iso)).total_seconds() / 3600.0
    return _gpv_frame(mdl, iso, max(1, min(nmax, _gpv_n_from_hours(mdl, h))))

def _gpv_warm(loc_sig, target_utc, day_offset):
    """Nền: tải sẵn khung 18:00 của các đêm 0..6 (theo bảng) cho vị trí hiện tại, và khung của các chế độ KHÁC ở thời điểm đích
    → đổi đêm trên bảng hoặc đổi vùng trên Map gần như tức thì."""
    key = ("w", loc_sig, target_utc.date().isoformat())
    if _gpv_cget(key) is not None:
        return
    _gpv_cset(key, 1, 600)
    base = target_utc - timedelta(days=day_offset)
    def _nights():
        for k in sorted(range(7), key=lambda k: abs(k - day_offset)):         # đêm gần đêm đang xem trước
            try:
                tu = base + timedelta(days=k)
                mdl, iso = _gpv_pick(loc_sig[0], loc_sig[1], tu)
                if iso:
                    _gpv_frame_for(mdl, iso, tu)
            except Exception:
                pass
    def _others():
        for mdl in _GPV_MODELS:
            try:
                iso = _gpv_latest_init(mdl)
                if iso and (mdl != "msm" or (target_utc - datetime.fromisoformat(iso)).total_seconds() / 3600.0 <= 39):
                    _gpv_frame_for(mdl, iso, target_utc)
            except Exception:
                pass
    _RT["pool"].submit(_nights)
    _RT["pool"].submit(_others)

def _gpv_manual():
    st.session_state.gpv_follow = False           # bạn đã chỉnh tay → ngừng tự theo giờ hiện tại

def _gpv_step(d):
    st.session_state.gpv_follow = False
    st.session_state.gpv_n = max(1, min(st.session_state.get("gpv_max", 1), st.session_state.get("gpv_n", 1) + d))

def _gpv_auto_model(lat, lon):
    """Chế độ GPV phù hợp với vị trí đang chọn.
    • Trong khung bản đồ Kanto 39h (34.5–37.25°N, 137–141°E: Tokyo, Kanagawa, Saitama, Chiba, Nagano, Yamanashi,
      Shizuoka, Tochigi, Ibaraki, Gunma) → 'msm' (Kanto 39h).
    • Phía bắc Kanto (Tohoku, Hokkaido, Niigata...) hoặc phía đông-nam (đảo Izu/Ogasawara) → 'gsm' (East Japan).
    • Phía tây/nam (Chubu phía tây, Kinki, Chugoku, Shikoku, Kyushu, Okinawa) → 'gsmw' (West Japan)."""
    if 34.5 <= lat <= 37.25 and 137.0 <= lon <= 141.0:
        return "msm"
    if lat > 37.25:
        return "gsm" if lon >= 137.0 else "gsmw"
    return "gsm" if lon >= 138.0 else "gsmw"

_gpv_frag_deco = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", None)
_gpv_fragment = _gpv_frag_deco(run_every="10m") if _gpv_frag_deco else (lambda f: f)   # tự chạy lại mỗi 10 phút để thanh trượt theo giờ

@_gpv_fragment
def _gpv_viewer():
    import time as _t
    _labels = {k: v["label"] for k, v in _GPV_MODELS.items()}
    # Đồng bộ với BẢNG KẾT QUẢ: đổi địa điểm hoặc đổi ngày/đêm → tự chọn chế độ theo vùng + thời điểm (18:00 của đêm đang xem).
    # Kanto 39h chỉ phủ ~39h; đêm xa hơn → tự chuyển East Japan (264h). Sau đó vẫn đổi tay được (chỉ đặt lại khi đổi địa điểm/đêm).
    _loc_sig = (round(float(st.session_state.lat), 2), round(float(st.session_state.lon), 2))
    _target_utc = _gpv_target_utc()
    _sync_sig = (_loc_sig, _target_utc.date().isoformat())
    if st.session_state.get("gpv_sync_sig") != _sync_sig:
        st.session_state.gpv_sync_sig = _sync_sig
        st.session_state.gpv_model = _gpv_pick(_loc_sig[0], _loc_sig[1], _target_utc)[0]
        st.session_state.gpv_sig = None            # buộc đặt lại khung theo thời điểm đích
    if st.session_state.get("gpv_model") not in _GPV_MODELS:
        st.session_state.gpv_model = "msm"
    model = st.session_state.gpv_model
    st.markdown("### ☁️ GPV Weather")
    with st.container(key="gpv_box"):
        # hàng 1: chọn chế độ/vùng; hàng 2: ⬅️ [thanh trượt giờ] ➡️ — nằm trong cùng một khung, không xuống dòng trên iPhone
        st.radio("gpv_mode", list(_GPV_MODELS), key="gpv_model", horizontal=True,
                 format_func=lambda k: _labels[k], label_visibility="collapsed", on_change=_gpv_manual)
        model = st.session_state.gpv_model
        init_iso = _gpv_latest_init(model)
        if not init_iso:
            st.caption("JMA GPV is unavailable right now.")
            return
        _gpv_warm(_loc_sig, _target_utc, int(st.session_state.get("day_offset", 0) or 0))
        init = datetime.fromisoformat(init_iso)
        nmax = _gpv_nframes(model, init_iso)
        st.session_state.gpv_max = nmax
        _follow_night = int(st.session_state.get("day_offset", 0) or 0) == 0      # đêm 0 (đêm nay) → theo giờ hiện tại
        _now_h = (datetime.utcnow() - init).total_seconds() / 3600.0
        if st.session_state.get("gpv_sig") != (model, init_iso):   # đổi chế độ / lần chạy / đêm → đặt lại khung
            st.session_state.gpv_sig = (model, init_iso)
            st.session_state.gpv_follow = _follow_night
            _h = _now_h if _follow_night else (_target_utc - init).total_seconds() / 3600.0   # đêm khác: 18:00 của đêm đó
            st.session_state.gpv_n = max(1, min(nmax, _gpv_n_from_hours(model, _h)))
        if st.session_state.get("gpv_follow") and _follow_night:               # thanh trượt đi theo giờ thực (mỗi 10 phút kiểm tra)
            st.session_state.gpv_n = max(1, min(nmax, _gpv_n_from_hours(model, _now_h)))
        st.session_state.gpv_n = max(1, min(nmax, st.session_state.get("gpv_n", 1)))
        with st.container(key="gpv_nav"):
            st.button("⬅️", key="gpv_prev", on_click=_gpv_step, args=(-1,))
            st.button("➡️", key="gpv_next", on_click=_gpv_step, args=(1,))
            st.select_slider("gpv_time", options=list(range(1, nmax + 1)), key="gpv_n",
                             format_func=lambda n: (init + timedelta(hours=_gpv_off(model, n) + 9)).strftime("%m/%d (%a) %H:%M"),
                             label_visibility="collapsed", on_change=_gpv_manual)
    _n_show = int(st.session_state.gpv_n)
    try:
        try:
            _img = _gpv_frame(model, init_iso, _n_show)
        except Exception:
            # Lần chạy mới có thể vừa thay thế (ảnh cũ bị xoá) → dò lại và thử 1 lần NGAY TẠI CHỖ.
            # Không dùng st.rerun(): nó làm cả trang chạy lại lần nữa.
            _gpv_forget_init(model)
            _new_iso = _gpv_latest_init(model)
            if not _new_iso or _new_iso == init_iso:
                raise
            init_iso = _new_iso
            _n_show = max(1, min(_gpv_nframes(model, init_iso), _n_show))
            _img = _gpv_frame(model, init_iso, _n_show)
        try:
            st.image(_img, use_container_width=True)
        except TypeError:
            st.image(_img, use_column_width=True)
        # Tải sẵn xa hơn theo HƯỚNG đang bấm (6 khung phía trước, 1 khung phía sau)
        _dir = -1 if _n_show < st.session_state.get("gpv_prev_n", _n_show) else 1
        st.session_state.gpv_prev_n = _n_show
        _ahead = [_n_show + _dir * i for i in range(1, 7)] + [_n_show - _dir]
        _gpv_prefetch(model, init_iso, [n for n in _ahead if 1 <= n <= nmax])
    except Exception as _e:
        _code = getattr(getattr(_e, "response", None), "status_code", None)
        st.caption(f"This frame is unavailable ({'HTTP ' + str(_code) if _code else type(_e).__name__}).")

st.markdown("---")
st.markdown("""<style>
/* GPV: 2 khung KHÁC NHAU, mỗi selector chỉ trúng đúng 1 khối (không dùng "> div >" vì sẽ trúng cả khối lồng bên trong).
   Hỗ trợ cả 2 kiểu DOM của Streamlit: class nằm TRÊN stVerticalBlock, hoặc nằm trên wrapper bao ngoài nó. */
/* Khung ngoài (radio + hàng điều hướng): viền bo + xếp cột */
div.st-key-gpv_box[data-testid="stVerticalBlock"],
div.st-key-gpv_box > [data-testid="stVerticalBlock"] {
    display: flex !important; flex-direction: column !important; gap: 6px !important;
    width: 100% !important; box-sizing: border-box !important;
    background: rgba(255,255,255,0.03); border: 1px solid #1e293b; border-radius: 10px; padding: 6px 10px;
}
.st-key-gpv_box [data-testid="stElementContainer"] { margin: 0 !important; }
/* Hàng điều hướng ⬅️ ➡️ [slider]: KHÔNG viền/padding, luôn 1 hàng (PC & iPhone) */
div.st-key-gpv_nav[data-testid="stVerticalBlock"],
div.st-key-gpv_nav > [data-testid="stVerticalBlock"] {
    display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important;
    align-items: center !important; justify-content: flex-start !important; gap: 6px !important;
    width: 100% !important; border: 0 !important; padding: 0 !important; background: none !important;
}
.st-key-gpv_nav [data-testid="stElementContainer"] { margin: 0 !important; width: auto !important; flex: 0 0 auto !important; }
.st-key-gpv_nav [data-testid="stElementContainer"]:has([data-testid="stButton"]) { flex: 0 0 44px !important; width: 44px !important; }
.st-key-gpv_nav [data-testid="stButton"] button { width: 44px !important; min-width: 0 !important; padding: 0 !important; }
.st-key-gpv_nav [data-testid="stElementContainer"]:has([data-testid="stSlider"]) {
    flex: 0 0 260px !important; width: 260px !important; min-width: 0 !important; max-width: calc(100vw - 160px) !important;
}
.st-key-gpv_box [data-testid="stRadio"] label p { font-size: 13px; }
</style>""", unsafe_allow_html=True)
_gpv_viewer()

# ── SKY ALTITUDE CHART: Sun, Moon (đường liền, icon chạy theo giờ thực) + deep-sky tự chọn (nét đứt) ──────────────
st.markdown("---")
st.markdown("### 📊 Sky Altitude")

import plotly.graph_objects as go

# (id, tên, RA J2000 h:m:s, Dec J2000 d:m:s)
_SKY_TARGETS = [
    ("NGC 7822" , "NGC 7822 Cepheus Nebula"       , "0:03:36"     , "68:37:00"),
    ("M110"     , "Andromeda Satellite (M110)"    , "0:40:22"     , "41:41:07"),
    ("M31"      , "Andromeda Galaxy"              , "0:42:44.3"   , "41:16:09"),
    ("NGC 253"  , "Sculptor Galaxy"               , "0:47:33"     , "-25:17:18"),
    ("NGC 281"  , "Pacman Nebula"                 , "0:52:59"     , "56:37:19"),
    ("IC 63"    , "Ghost of Cassiopeia"           , "0:59:30"     , "60:54:00"),
    ("M33"      , "Triangulum Galaxy"             , "1:33:50.9"   , "30:39:37"),
    ("M74"      , "Phantom Galaxy"                , "1:36:42"     , "15:47:01"),
    ("M76"      , "Little Dumbbell"               , "1:42:20"     , "51:34:31"),
    ("NGC 869"  , "Double Cluster"                , "2:19:00"     , "57:09:00"),
    ("NGC 891"  , "Silver Sliver Galaxy"          , "2:22:33"     , "42:20:57"),
    ("IC 1805"  , "Heart Nebula"                  , "2:32:42"     , "61:27:00"),
    ("M34"      , "M34 Open Cluster"              , "2:42:05"     , "42:47:00"),
    ("M77"      , "Cetus A Galaxy"                , "2:42:41"     , "-0:00:48"),
    ("IC 1848"  , "Soul Nebula"                   , "2:51:36"     , "60:26:00"),
    ("NGC 1333" , "NGC 1333 Reflection Nebula"    , "3:29:11"     , "31:25:18"),
    ("IC 342"   , "Hidden Galaxy"                 , "3:46:48"     , "68:05:46"),
    ("M45"      , "Pleiades"                      , "3:47:24"     , "24:07:00"),
    ("NGC 1499" , "California Nebula"             , "4:03:18"     , "36:25:00"),
    ("IC 405"   , "Flaming Star Nebula"           , "5:16:29"     , "34:21:00"),
    ("M38"      , "M38 Open Cluster"              , "5:28:42"     , "35:51:18"),
    ("M1"       , "Crab Nebula"                   , "5:34:31.9"   , "22:00:52"),
    ("M42"      , "Orion Nebula"                  , "5:35:17.3"   , "-5:23:28"),
    ("M36"      , "M36 Open Cluster"              , "5:36:18"     , "34:08:24"),
    ("IC 434"   , "Horsehead Nebula"              , "5:40:59"     , "-2:27:30"),
    ("NGC 2024" , "Flame Nebula"                  , "5:41:42"     , "-1:51:00"),
    ("M78"      , "M78 Reflection Nebula"         , "5:46:46"     , "0:00:50"),
    ("M37"      , "M37 Open Cluster"              , "5:52:18"     , "32:33:12"),
    ("M35"      , "M35 Open Cluster"              , "6:09:00"     , "24:21:00"),
    ("NGC 2174" , "Monkey Head Nebula"            , "6:09:40"     , "20:30:00"),
    ("IC 443"   , "Jellyfish Nebula"              , "6:16:51"     , "22:47:00"),
    ("NGC 2244" , "Rosette Nebula"                , "6:31:55"     , "4:56:30"),
    ("NGC 2237" , "Rosette Nebula"                , "6:33:45"     , "4:59:54"),
    ("NGC 2264" , "Cone & Christmas Tree"         , "6:40:58"     , "9:53:44"),
    ("M41"      , "M41 Open Cluster"              , "6:46:00"     , "-20:45:00"),
    ("IC 2177"  , "Seagull Nebula"                , "7:04:25"     , "-10:27:18"),
    ("NGC 2392" , "Eskimo Nebula"                 , "7:29:10"     , "20:54:42"),
    ("M47"      , "M47 Open Cluster"              , "7:36:35"     , "-14:29:00"),
    ("NGC 2403" , "NGC 2403 Galaxy"               , "7:36:51"     , "65:36:09"),
    ("M46"      , "M46 Open Cluster"              , "7:41:46"     , "-14:48:36"),
    ("M48"      , "M48 Open Cluster"              , "8:13:43"     , "-5:45:00"),
    ("M44"      , "Beehive Cluster"               , "8:40:24"     , "19:40:00"),
    ("M67"      , "M67 Open Cluster"              , "8:51:18"     , "11:48:00"),
    ("M81"      , "Bode's Galaxy"                 , "9:55:33.2"   , "69:03:55"),
    ("M82"      , "Cigar Galaxy"                  , "9:55:52"     , "69:40:47"),
    ("M95"      , "M95 Galaxy"                    , "10:43:58"    , "11:42:14"),
    ("M96"      , "M96 Galaxy"                    , "10:46:46"    , "11:49:12"),
    ("M105"     , "M105 Galaxy"                   , "10:47:50"    , "12:34:54"),
    ("M108"     , "Surfboard Galaxy"              , "11:11:31"    , "55:40:27"),
    ("M97"      , "Owl Nebula"                    , "11:14:48"    , "55:01:08"),
    ("M65"      , "Leo Triplet"                   , "11:18:56"    , "13:05:32"),
    ("M66"      , "M66 Galaxy"                    , "11:20:15"    , "12:59:30"),
    ("M109"     , "M109 Galaxy"                   , "11:57:36"    , "53:22:28"),
    ("M99"      , "Coma Pinwheel (M99)"           , "12:18:50"    , "14:24:59"),
    ("M106"     , "M106 Galaxy"                   , "12:18:58"    , "47:18:13"),
    ("M100"     , "M100 Galaxy"                   , "12:22:55"    , "15:49:21"),
    ("M84"      , "M84 Galaxy"                    , "12:25:04"    , "12:53:13"),
    ("M87"      , "Virgo A (M87)"                 , "12:30:49"    , "12:23:28"),
    ("NGC 4565" , "Needle Galaxy"                 , "12:36:21"    , "25:59:15"),
    ("M104"     , "Sombrero Galaxy"               , "12:39:59"    , "-11:37:23"),
    ("M94"      , "Croc's Eye (M94)"              , "12:50:53"    , "41:07:14"),
    ("M64"      , "Black Eye Galaxy"              , "12:56:44"    , "21:40:58"),
    ("M63"      , "Sunflower Galaxy"              , "13:15:49"    , "42:01:45"),
    ("NGC 5139" , "Omega Centauri"                , "13:26:46"    , "-47:28:37"),
    ("M51"      , "Whirlpool Galaxy"              , "13:29:52.7"  , "47:11:43"),
    ("M83"      , "Southern Pinwheel"             , "13:37:01"    , "-29:51:56"),
    ("M3"       , "M3 Globular Cluster"           , "13:42:11"    , "28:22:32"),
    ("M101"     , "Pinwheel Galaxy"               , "14:03:12.5"  , "54:20:57"),
    ("M5"       , "M5 Globular Cluster"           , "15:18:34"    , "2:04:58"),
    ("M4"       , "M4 Globular Cluster"           , "16:23:35"    , "-26:31:33"),
    ("Rho Oph"  , "Rho Ophiuchi"                  , "16:25:35.1"  , "-23:26:50"),
    ("M13"      , "Hercules Cluster"              , "16:41:41.2"  , "36:27:37"),
    ("M10"      , "M10 Globular Cluster"          , "16:57:09"    , "-4:05:58"),
    ("M92"      , "M92 Globular Cluster"          , "17:17:07"    , "43:08:10"),
    ("M6"       , "Butterfly Cluster (M6)"        , "17:40:20"    , "-32:15:00"),
    ("M7"       , "Ptolemy Cluster (M7)"          , "17:53:51"    , "-34:47:36"),
    ("M20"      , "Trifid Nebula"                 , "18:02:23"    , "-23:01:48"),
    ("M8"       , "Lagoon Nebula"                 , "18:03:37"    , "-24:23:12"),
    ("M24"      , "Sagittarius Star Cloud"        , "18:16:54"    , "-18:33:00"),
    ("M16"      , "Eagle Nebula"                  , "18:18:48"    , "-13:49:00"),
    ("M17"      , "Omega Nebula"                  , "18:20:47"    , "-16:10:36"),
    ("M22"      , "M22 Globular Cluster"          , "18:36:24"    , "-23:54:17"),
    ("M11"      , "Wild Duck Cluster"             , "18:51:05"    , "-6:16:12"),
    ("M57"      , "Ring Nebula"                   , "18:53:35.1"  , "33:01:45"),
    ("M27"      , "Dumbbell Nebula"               , "19:59:36.3"  , "22:43:16"),
    ("NGC 6888" , "Crescent Nebula"               , "20:12:07"    , "38:21:18"),
    ("NGC 6946" , "Fireworks Galaxy"              , "20:34:52"    , "60:09:14"),
    ("NGC 6960" , "Western Veil Nebula"           , "20:45:42"    , "30:43:00"),
    ("NGC 6992" , "Veil Nebula"                   , "20:56:24"    , "31:43:00"),
    ("NGC 7000" , "North America Nebula"          , "20:58:47"    , "44:19:48"),
    ("M15"      , "M15 Globular Cluster"          , "21:29:58"    , "12:10:01"),
    ("M39"      , "M39 Open Cluster"              , "21:31:48"    , "48:26:00"),
    ("M2"       , "M2 Globular Cluster"           , "21:33:27"    , "-0:49:24"),
    ("IC 1396"  , "Elephant's Trunk"              , "21:39:06"    , "57:30:00"),
    ("NGC 7293" , "Helix Nebula"                  , "22:29:39"    , "-20:50:14"),
    ("NGC 7331" , "Deer Lick Galaxy"              , "22:37:04"    , "34:24:56"),
    ("NGC 7380" , "Wizard Nebula"                 , "22:47:21"    , "58:06:00"),
    ("NGC 7635" , "Bubble Nebula"                 , "23:20:48"    , "61:12:06"),
    ("M52"      , "M52 Open Cluster"              , "23:24:48"    , "61:35:36"),
    ("GC"       , "Galactic Center (Milky Way)"   , "17:45:40.04" , "-29:00:28.1"),
]
_SKY_COLORS = ["#a78bfa", "#34d399", "#f472b6", "#60a5fa", "#fb923c", "#f87171", "#2dd4bf", "#c084fc"]

# ── Sun brightness: opacity gradient theo Sun altitude (nền cam nhạt dần khi trời sáng) ────────────────────────
def _sun_bright_opacity(sun_alt):
    if sun_alt <= -13:
        return 0.0
    return round(min(max((sun_alt + 13) / 23.0 * 0.50, 0.0), 0.50), 3)

@st.cache_data(ttl=3600, show_spinner=False)
def _sky_series(lat, lon, t0_iso, n_hours, utc_off_h, target_ids, step_min=5):
    """Độ cao Sun, Moon và các deep-sky đã chọn, mỗi 10 phút từ t0 (giờ địa phương) → đường cong mượt, đúng giờ."""
    obs = ephem.Observer()
    obs.lat, obs.lon = str(lat), str(lon)
    obs.pressure = 0
    obs.epoch = ephem.J2000
    sun, moon = ephem.Sun(), ephem.Moon()
    bodies = {}
    for tid in target_ids:
        _id, _nm, ra, dec = next(x for x in _SKY_TARGETS if x[0] == tid)
        b = ephem.FixedBody()
        b._ra, b._dec, b._epoch = ephem.hours(ra), ephem.degrees(dec), ephem.J2000
        bodies[tid] = b
    t0 = datetime.fromisoformat(t0_iso)
    xs, out = [], {"Sun": [], "Moon": [], **{tid: [] for tid in target_ids}}
    for k in range(int(n_hours * 60 / step_min) + 1):
        loc = t0 + timedelta(minutes=step_min * k)
        obs.date = ephem.Date(loc - timedelta(hours=utc_off_h))
        xs.append(loc.isoformat())
        sun.compute(obs);  out["Sun"].append(round(math.degrees(float(sun.alt)), 2))
        moon.compute(obs); out["Moon"].append(round(math.degrees(float(moon.alt)), 2))
        for tid, b in bodies.items():
            b.compute(obs)
            out[tid].append(round(math.degrees(float(b.alt)), 2))
    return xs, out

def _sky_now_alts(lat, lon):
    """Độ cao Mặt Trời / Mặt Trăng NGAY BÂY GIỜ."""
    obs = ephem.Observer()
    obs.lat, obs.lon = str(lat), str(lon)
    obs.pressure = 0
    obs.epoch = ephem.J2000
    obs.date = ephem.Date(datetime.utcnow())
    s, m = ephem.Sun(), ephem.Moon()
    s.compute(obs); m.compute(obs)
    return math.degrees(float(s.alt)), math.degrees(float(m.alt))

def _sun_img_b64():
    """Mặt trời: đĩa tròn 100% vàng + quầng sáng + 12 tia nắng (dài/ngắn xen kẽ) bên ngoài."""
    import base64 as _b64
    rays = ""
    for k in range(12):
        ang = math.radians(k * 30)
        r0, r1 = 36.0, (49.0 if k % 2 == 0 else 44.0)
        rays += (f'<line x1="{50 + r0 * math.cos(ang):.1f}" y1="{50 + r0 * math.sin(ang):.1f}" '
                 f'x2="{50 + r1 * math.cos(ang):.1f}" y2="{50 + r1 * math.sin(ang):.1f}"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="40" height="40"><defs>'
           '<radialGradient id="g" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff7b0"/>'
           '<stop offset=".65" stop-color="#fde047"/><stop offset="1" stop-color="#f59e0b"/></radialGradient>'
           '<radialGradient id="h" cx="50%" cy="50%" r="50%"><stop offset=".55" stop-color="#fde047" stop-opacity=".45"/>'
           '<stop offset="1" stop-color="#fde047" stop-opacity="0"/></radialGradient></defs>'
           '<circle cx="50" cy="50" r="46" fill="url(#h)"/>'
           f'<g stroke="#fbbf24" stroke-width="4.5" stroke-linecap="round">{rays}</g>'
           '<circle cx="50" cy="50" r="27" fill="url(#g)"/></svg>')
    return _b64.b64encode(svg.encode("utf-8")).decode("ascii")

_sky_fragment = st.fragment(run_every="5m") if hasattr(st, "fragment") else (lambda f: f)

@_sky_fragment
def _sky_chart(lat, lon, utc_off_h, moon_date):
    """Biểu đồ độ cao theo THỜI GIAN THỰC. Dữ liệu 72h [now−24h, now+48h]; khung nhìn mặc định 12h [now−3h, now+9h].
    Kéo chuột / vuốt tay sang trái-phải để xem thời điểm khác. Chạy lại mỗi 5 phút: nếu chưa kéo thì khung tự trượt theo
    giờ thực, nếu đã kéo (uirevision) thì giữ nguyên vị trí đang xem. Icon Sun/Moon luôn nằm ở vạch "now"."""
    _STEP = 5                                   # phút / mẫu — khớp với chu kỳ rerun của fragment
    now_local = datetime.utcnow() + timedelta(hours=utc_off_h)
    now_local = now_local.replace(second=0, microsecond=0)
    now_local -= timedelta(minutes=now_local.minute % _STEP)
    data_t0 = now_local - timedelta(hours=24)
    data_h = 240                                # now−24h … now+9 ngày (10 ngày)
    view_a, view_b = now_local - timedelta(hours=3), now_local + timedelta(hours=9)
    moon_b64 = _moon_img_b64(moon_date, ring=True, halo=True)   # pha trăng = đêm đang chọn (giống khung MOON PHASE)

    ids = [x[0] for x in _SKY_TARGETS]
    names = {x[0]: x[1] for x in _SKY_TARGETS}
    _mo = (datetime.utcnow() + timedelta(hours=utc_off_h)).month
    _def_t = "M42" if _mo in (11, 12, 1, 2, 3) else ("Rho Oph" if _mo in (4, 5, 6, 7, 8) else "M31")
    _kw = dict(default=[_def_t], key="sky_targets", max_selections=6, label_visibility="collapsed",
               format_func=lambda i: f"{i} · {names[i]}")
    try:
        sel = st.multiselect("Deep-sky targets", ids, placeholder="Choose deep-sky targets (up to 6)", **_kw)
    except TypeError:
        sel = st.multiselect("Deep-sky targets", ids, **_kw)

    xs, series = _sky_series(lat, lon, data_t0.isoformat(), data_h, utc_off_h, tuple(sel), _STEP)
    X = [datetime.fromisoformat(s) for s in xs]
    t0, t_end = X[0], X[-1]
    fig = go.Figure()

    # nền cam theo độ sáng Mặt Trời: 1 heatmap mịn (mỗi mẫu 5 phút, nội suy) thay cho các dải theo giờ
    _z = [_sun_bright_opacity(v) for v in series["Sun"]]
    fig.add_trace(go.Heatmap(x=X, y=[-1000, 1000], z=[_z, _z], zmin=0, zmax=0.5, zsmooth="best",
                             colorscale=[[0, "rgba(251,146,60,0)"], [1, "rgba(251,146,60,0.55)"]],
                             showscale=False, hoverinfo="skip", xgap=0, ygap=0))

    # Moon, Sun: đường LIỀN
    fig.add_trace(go.Scatter(x=X, y=series["Moon"], mode="lines", name=f"🌙 Moon {get_moon_phase_percent(moon_date)[0]}%", hoverinfo="skip",
                             line=dict(color="#fbbf24", width=4), fill="tozeroy", fillcolor="rgba(251,191,36,0.20)"))
    fig.add_trace(go.Scatter(x=X, y=series["Sun"], mode="lines", name="☀️ Sun", hoverinfo="skip",
                             line=dict(color="#38bdf8", width=4)))
    # deep-sky: đường NÉT ĐỨT
    for j, tid in enumerate(sel):
        fig.add_trace(go.Scatter(x=X, y=series[tid], mode="lines", name=f"{tid} {names[tid]}", hoverinfo="skip",
                                 line=dict(color=_SKY_COLORS[j % len(_SKY_COLORS)], width=3.5, dash="dash")))

    fig.add_hline(y=0, line=dict(color="#64748b", dash="dot", width=1.5))      # đường chân trời
    fig.add_shape(type="line", xref="x", yref="paper", x0=now_local, x1=now_local, y0=0, y1=1,
                  line=dict(color="rgba(250,204,21,0.55)", dash="dot", width=1.5))   # vạch "now"
    # vạch nửa đêm + ngày, để biết đang xem ngày nào khi kéo sang hai bên
    _tk = datetime(t0.year, t0.month, t0.day)
    while _tk < t_end:
        if _tk >= t0 and _tk.hour % 6 == 0:
            _m = _tk.hour == 0
            fig.add_shape(type="line", xref="x", yref="paper", x0=_tk, x1=_tk, y0=0, y1=1, layer="below",
                          line=dict(color="rgba(203,213,225,0.80)" if _m else "rgba(148,163,184,0.70)",
                                    dash="solid", width=1.6 if _m else 1.2))
            if _m:
                fig.add_annotation(x=_tk, xref="x", y=1, yref="paper", yanchor="bottom", showarrow=False,
                                   text=f"{_tk.month}/{_tk.day}", font=dict(color="#cbd5e1", size=11))
        _tk += timedelta(hours=6)

    allv = [v for vals in series.values() for v in vals]
    ymin, ymax = max(-95.0, min(allv) - 6), min(95.0, max(allv) + 8)      # tự co giãn để ôm trọn mọi đối tượng đang hiển thị

    # icon Sun / Moon ở vạch "now" (luôn nằm trong dữ liệu)
    s_alt, m_alt = _sky_now_alts(lat, lon)
    box_h = (ymax - ymin) * 30 / 380.0                              # ~30px theo trục y
    box_w = 12 * 3600 * 1000 * 30 / 260.0                           # theo khung nhìn 12h; sizing='contain' giữ icon tròn
    for src, alt, sc in ((f"data:image/svg+xml;base64,{_sun_img_b64()}", s_alt, 1.5),     # Sun to gấp 1.5 lần
                         (f"data:image/svg+xml;base64,{moon_b64}", m_alt, 2.0)):          # Moon: ảnh có thêm quầng sáng → khung gấp đôi
        fig.add_layout_image(dict(source=src, xref="x", yref="y", x=now_local.isoformat(), y=alt,
                                  sizex=box_w * sc, sizey=box_h * sc, xanchor="center", yanchor="middle",
                                  sizing="contain", layer="above"))

    # KHÔNG đặt minallowed/maxallowed: khi kéo quá biên, plotly co hẹp khung thời gian (bị "phóng to"). Khung luôn giữ 12h.
    # tick0 = nửa đêm → nhãn giờ và đường kẻ dọc cùng neo vào các mốc giờ chẵn; đường kẻ phụ mỗi 15 phút.
    _tick0 = datetime(t0.year, t0.month, t0.day)
    _ax = dict(type="date", tickmode="linear", tick0=_tick0, dtick=2 * 3600000, tickformat="%H:%M",
               ticks="", ticklabelposition="inside", showgrid=True, gridcolor="rgba(71,85,105,0.45)", gridwidth=1,
               range=[view_a, view_b], fixedrange=False)
    try:
        fig.update_layout(xaxis=dict(**_ax, minor=dict(tick0=_tick0, dtick=900000, showgrid=True,
                                                         gridcolor="rgba(71,85,105,0.18)", gridwidth=1, ticks="")))
    except Exception:   # plotly cũ chưa có minor grid
        fig.update_layout(xaxis=_ax)
    try:   # plotly mới: đẩy nhãn trục vào trong khỏi mép; bản cũ bỏ qua
        fig.update_layout(xaxis=dict(ticklabelstandoff=6), yaxis=dict(ticklabelstandoff=8))
        _so = True
    except Exception:
        _so = False
    fig.update_layout(
        height=480, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.0)",
        font=dict(color="#94a3b8", size=12),
        yaxis=dict(gridcolor="rgba(71,85,105,0.3)", title=None, zeroline=False, fixedrange=True, range=[ymin, ymax],
                   tickmode="linear", tick0=0, dtick=20, ticks="", ticklabelposition="inside", automargin=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(color="#cbd5e1"), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=4, r=4, t=40, b=4), hovermode=False, dragmode=False,
        uirevision=f"sky-{lat:.3f}-{lon:.3f}",
        meta=dict(home=[view_a.isoformat(), view_b.isoformat()]))
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False, "scrollZoom": False, "doubleClick": False,
                            "showAxisDragHandles": False, "staticPlot": False})

st.markdown("""<style>
/* Sky Altitude: con trỏ bàn tay (grab) thay cho mũi tên 4 hướng khi kéo trái/phải */
.js-plotly-plot .nsewdrag, .js-plotly-plot .drag, .js-plotly-plot .cursor-move { cursor: grab !important; }
.js-plotly-plot .nsewdrag:active, .js-plotly-plot .drag:active { cursor: grabbing !important; }
</style>""", unsafe_allow_html=True)
# ── Sky Altitude: icon Sun/Moon trượt theo đường của chúng khi kéo xem giờ khác (JS chạy ở trang cha) ──
_SKY_ICON_JS = """
(function(){
  if (window.__skyIconBind) return; window.__skyIconBind = 1;
  function ms(v){ if (typeof v === 'number') return v; var q = String(v).replace(' ', 'T'); if (!/[Zz]|[+][0-9]{2}:?[0-9]{2}$/.test(q)) q += 'Z'; return new Date(q).getTime(); }
  function interp(tr, t){
    var xs = tr.x, ys = tr.y, n = xs.length; if (!n) return null;
    var lo = 0, hi = n - 1;
    if (t <= ms(xs[0])) return ys[0]; if (t >= ms(xs[hi])) return ys[hi];
    while (hi - lo > 1){ var mid = (lo + hi) >> 1; if (ms(xs[mid]) <= t) lo = mid; else hi = mid; }
    var a = ms(xs[lo]), b = ms(xs[hi]); var f = b > a ? (t - a) / (b - a) : 0;
    return ys[lo] + (ys[hi] - ys[lo]) * f;
  }
  function isSky(gd){
    try { return gd && gd.layout && gd.layout.images && gd.layout.images.length === 2 && gd.data.some(function(d){ return d.name && d.name.indexOf('Moon') >= 0; }); } catch (e) { return false; }
  }
  function upd(gd){
    try {
      var r = gd._fullLayout.xaxis.range; var a = ms(r[0]), b = ms(r[1]);
      var t = a + (b - a) * 0.25;
      var sun = null, moon = null;
      gd.data.forEach(function(d){ if (!d.name) return; if (d.name.indexOf('Sun') >= 0) sun = d; if (d.name.indexOf('Moon') >= 0) moon = d; });
      var iso = new Date(t + 9 * 0).toISOString();
      var u = {}; var tt = new Date(t);
      var off = gd.__skyOff; if (off == null) { off = 0; }
      var s = sun && interp(sun, t), m = moon && interp(moon, t);
      if (s == null || m == null) return;
      var X = gd.data[0].x; var sample = String(X && X[0]);
      // dữ liệu trục x là chuỗi giờ địa phương (không múi giờ): dựng lại chuỗi cùng dạng
      var p = function(n){ return (n < 10 ? '0' : '') + n; };
      var d = new Date(t);
      var str = d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate()) + 'T' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes()) + ':00';
      try {
        var mm = window.__moonMap; if (mm) {
          var nd = new Date(t);
          var key = nd.getUTCFullYear() + '-' + p(nd.getUTCMonth() + 1) + '-' + p(nd.getUTCDate());
          var e = mm[key];
          if (e && window.__moonKey !== key) {
            window.__moonKey = key;
            window.__moonRing = 'data:image/svg+xml;base64,' + e[2];
            window.__moonPctTxt = Number(e[0]).toFixed(1) + '%';
          }
        }
      } catch (e2) {}
      if (window.__moonRing && window.__moonRingSet !== window.__moonRing) { u['images[1].source'] = window.__moonRing; window.__moonRingSet = window.__moonRing; }
      if (window.__moonPctTxt) {
        var mi = -1; gd.data.forEach(function(dd, i){ if (dd.name && dd.name.indexOf('Moon') >= 0) mi = i; });
        var nm = '🌙 Moon ' + window.__moonPctTxt;
        if (mi >= 0 && gd.data[mi].name !== nm) { try { Plotly.restyle(gd, {name: nm}, [mi]); } catch (e3) {} }
      }
      u['images[0].x'] = str; u['images[0].y'] = s; u['images[1].x'] = str; u['images[1].y'] = m;
      gd.__skyBusy = 1;
      Plotly.relayout(gd, u).then(function(){ gd.__skyBusy = 0; }, function(){ gd.__skyBusy = 0; });
    } catch (e) { gd.__skyBusy = 0; }
  }
  function syncHome(gd){
    try {
      var host = gd.parentElement; if (!host) return;
      var b = host.querySelector('.sky-home');
      if (!b) {
        host.style.position = 'relative';
        b = document.createElement('button'); b.type = 'button'; b.className = 'sky-home'; b.textContent = '⌂';
        b.title = 'Về hôm nay / Back to now';
        b.style.cssText = 'position:absolute;top:8px;right:8px;z-index:20;width:28px;height:24px;padding:0;line-height:22px;'
          + 'font-size:16px;color:#e2e8f0;background:rgba(15,23,42,.35);border:1px solid rgba(255,255,255,.28);border-radius:8px;'
          + '-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);cursor:pointer;transition:opacity .2s;';
        b.onclick = function(ev){
          ev.preventDefault(); ev.stopPropagation();
          var h = gd.layout && gd.layout.meta && gd.layout.meta.home;
          if (h) Plotly.relayout(gd, {'xaxis.range': [h[0], h[1]]});
        };
        host.appendChild(b);
      }
      var sz = gd._fullLayout && gd._fullLayout._size;      // nút nằm TRONG vùng đồ thị, góc trên-phải
      if (sz) { b.style.right = 'auto'; b.style.top = (gd.offsetTop + sz.t + 6) + 'px'; b.style.left = (gd.offsetLeft + sz.l + sz.w - 34) + 'px'; }
      var home = gd.layout && gd.layout.meta && gd.layout.meta.home;
      var r = gd._fullLayout && gd._fullLayout.xaxis && gd._fullLayout.xaxis.range;
      var away = !!(home && r && Math.abs(ms(r[0]) - ms(home[0])) > 6 * 60 * 1000);
      b.style.opacity = away ? '1' : '0.3'; b.style.pointerEvents = away ? 'auto' : 'none';
    } catch (e) {}
  }
  function bind(gd){
    if (gd.__skyBound) return; gd.__skyBound = 1;
    gd.on('plotly_relayout', function(){ syncHome(gd); });
    gd.on('plotly_afterplot', function(){ syncHome(gd); });
    // Kéo NGANG để dịch biểu đồ (tự xử lý, thay cho dragmode pan của Plotly vốn chặn luôn thao tác cuộn trang);
    // kéo DỌC thì không đụng tới → trang cuộn bình thường (chuột lẫn cảm ứng).
    (function(){
      var sx = 0, sy = 0, r0 = null, mode = null, pend = null, raf = 0, isMouse = false;
      function begin(x, y, mouse){
        var r = gd._fullLayout && gd._fullLayout.xaxis && gd._fullLayout.xaxis.range; if (!r) return;
        sx = x; sy = y; r0 = [ms(r[0]), ms(r[1])]; mode = null; isMouse = mouse;
      }
      function apply(){
        raf = 0; if (!pend) return; var q = pend; pend = null;
        try { Plotly.relayout(gd, {'xaxis.range': [new Date(q[0]).toISOString().slice(0, 19), new Date(q[1]).toISOString().slice(0, 19)]}); } catch (e) {}
      }
      function move(x, y, ev){
        if (!r0) return; var dx = x - sx, dy = y - sy;
        if (mode === null) { if (Math.abs(dx) < 5 && Math.abs(dy) < 5) return; mode = Math.abs(dx) > Math.abs(dy) ? 'h' : 'v'; }
        if (mode !== 'h') return;
        if (ev && ev.cancelable) ev.preventDefault();
        var w = (gd._fullLayout && gd._fullLayout._size && gd._fullLayout._size.w) || gd.clientWidth || 300;
        var shift = -dx / w * (r0[1] - r0[0]);
        pend = [r0[0] + shift, r0[1] + shift];
        if (!raf) raf = requestAnimationFrame(apply);
      }
      function end(){ r0 = null; mode = null; }
      gd.addEventListener('touchstart', function(e){ if (e.touches.length === 1) begin(e.touches[0].clientX, e.touches[0].clientY, false); else end(); }, {passive: true});
      gd.addEventListener('touchmove', function(e){ if (e.touches.length === 1 && !isMouse) move(e.touches[0].clientX, e.touches[0].clientY, e); }, {passive: false});
      gd.addEventListener('touchend', end, {passive: true}); gd.addEventListener('touchcancel', end, {passive: true});
      gd.addEventListener('mousedown', function(e){ if (e.button !== 0 || (e.target && e.target.closest && e.target.closest('.sky-home'))) return; begin(e.clientX, e.clientY, true); e.preventDefault(); });
      window.addEventListener('mousemove', function(e){ if (r0 && isMouse) move(e.clientX, e.clientY, null); });
      window.addEventListener('mouseup', function(){ if (isMouse) end(); });
    })();
    var q = 0;
    function sched(ev){
      if (gd.__skyBusy) return;
      if (ev && Object.keys(ev).some(function(k){ return k.indexOf('images') === 0; })) return;
      if (q) return; q = 1; requestAnimationFrame(function(){ q = 0; upd(gd); });
    }
    gd.on('plotly_relayouting', sched); gd.on('plotly_relayout', sched);
  }
  setInterval(function(){
    try {
      document.querySelectorAll('.js-plotly-plot').forEach(function(gd){ if (isSky(gd)) { bind(gd); syncHome(gd); } });
    } catch (e) {}
  }, 1500);
})();
"""
_sky_chart(float(st.session_state.lat), float(st.session_state.lon), float(loc_utc_offset_h), target_date)
import datetime as _dtm
_moon_map = {}
for _k in range(-3, 12):
    try:
        _dk = target_date + _dtm.timedelta(days=_k)
        _moon_map[_dk.strftime("%Y-%m-%d")] = [get_moon_phase_percent(_dk)[0], _moon_img_b64(_dk), _moon_img_b64(_dk, ring=True, halo=True)]
    except Exception:
        pass
_mkw_comp.html("<script>(function(){try{var P=window.parent;P.__moonMap=" + _json_sel.dumps(_moon_map) + ";P.__moonKey=null;}catch(e){}})();</script>", height=0)
_mkw_comp.html("<script>(function(){try{var P=window.parent;if(P.__skyIconBind)return;var s=P.document.createElement('script');s.textContent=" + _json_sel.dumps(_SKY_ICON_JS).replace('</', '<\\/') + ";P.document.head.appendChild(s);}catch(e){}})();</script>", height=0)

# Legend note

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown('<div class="footer-copyright">© Copyright: fcbzune</div>', unsafe_allow_html=True)

# ── CAMERA: nạp sau khi bảng, Clear Sky Chart, GPV và Sky Altitude đã hiện ─────
with _cam_slot:
    _cam_render()

# ── TODAY HIGHLIGHT: tính sau cùng để trang hiện ra trước ─────────────────────

# ── Thời tiết đêm nay của mọi địa điểm → menu vùng miền trên map (qua cầu nối parent.__astroWx) ──
# Dữ liệu được tải nền ngay khi mở web; fragment này đẩy thêm kết quả mới sang menu mỗi vài giây cho tới khi đủ.
def _wx_bridge_emit():
    try:
        _d = dict(list(_wx_sum_store().items()))
    except Exception:
        _d = {}
    if len(_d) == st.session_state.get("_wx_n", -1):
        return
    st.session_state["_wx_n"] = len(_d)
    _payload = _json_sel.dumps(_d, separators=(",", ":"))
    _mkw_comp.html("<script>(function(){try{var P=window.parent;P.__astroWx=" + _payload
                   + ";P.dispatchEvent(new P.CustomEvent('astro-wx'));}catch(e){}})();</script>", height=0)

st.session_state["_wx_n"] = -1
try:
    _wx_frag = st.fragment(run_every=4)(_wx_bridge_emit)
except Exception:
    _wx_frag = _wx_bridge_emit
_wx_frag()
