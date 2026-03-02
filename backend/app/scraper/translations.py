"""Маппинги JP → EN для брендов, цветов и моделей (carsensor.net)."""

BRAND_JP_TO_EN: dict[str, str] = {
    "トヨタ": "Toyota",
    "ホンダ": "Honda",
    "日産": "Nissan",
    "スズキ": "Suzuki",
    "ダイハツ": "Daihatsu",
    "マツダ": "Mazda",
    "スバル": "Subaru",
    "三菱": "Mitsubishi",
    "ＢＭＷ": "BMW",
    "フォルクスワーゲン": "Volkswagen",
    "レクサス": "Lexus",
    "ミニ": "Mini",
    "メルセデス・ベンツ": "Mercedes-Benz",
    "メルセデスＡＭＧ": "Mercedes-AMG",
    "ルノー": "Renault",
    "フィアット": "Fiat",
    "プジョー": "Peugeot",
    "アウディ": "Audi",
    "ボルボ": "Volvo",
    "ジープ": "Jeep",
    "シトロエン": "Citroën",
    "スマート": "Smart",
    "アルファ\u3000ロメオ": "Alfa Romeo",
    "ランドローバー": "Land Rover",
    "アバルト": "Abarth",
    "ポルシェ": "Porsche",
    "ジャガー": "Jaguar",
    "フォード": "Ford",
}

# Базовые цвета — первый иероглиф определяет цвет.
# translate_color() сканирует строку посимвольно и возвращает первое совпадение.
_BASE_COLOR_MAP: dict[str, str] = {
    "白": "White",
    "黒": "Black",
    "銀": "Silver",
    "赤": "Red",
    "青": "Blue",
    "灰": "Gray",
    "茶": "Brown",
    "緑": "Green",
    "紺": "Navy",
    "紫": "Purple",
    "黄": "Yellow",
    "桃": "Pink",
    "橙": "Orange",
    "金": "Gold",
    "象": "Ivory",  # 象牙
    "銅": "Bronze",
}

# Модели с катаканой / смешанные.
# Чисто латинские (N-BOX, CX-5, 86, ...) определяются автоматически в translate_model().
MODEL_JP_TO_EN: dict[str, str] = {
    # Toyota
    "アクア": "Aqua",
    "アルファード": "Alphard",
    "アルファードハイブリッド": "Alphard Hybrid",
    "エスクァイア": "Esquire",
    "エスティマ": "Estima",
    "エスティマハイブリッド": "Estima Hybrid",
    "オーリス": "Auris",
    "カムリ": "Camry",
    "カムリハイブリッド": "Camry Hybrid",
    "カローラ": "Corolla",
    "カローラアクシオ": "Corolla Axio",
    "カローラスポーツ": "Corolla Sport",
    "カローラツーリング": "Corolla Touring",
    "カローラフィールダー": "Corolla Fielder",
    "クラウン": "Crown",
    "クラウンアスリート": "Crown Athlete",
    "クラウンマジェスタ": "Crown Majesta",
    "クラウンロイヤル": "Crown Royal",
    "GRヤリス": "GR Yaris",
    "サクシードバン": "Succeed Van",
    "シエンタ": "Sienta",
    "スペイド": "Spade",
    "タウンエースバン": "TownAce Van",
    "タンク": "Tank",
    "ノア": "Noah",
    "ハイエース": "HiAce",
    "ハイエースバン": "HiAce Van",
    "ハリアー": "Harrier",
    "パッソ": "Passo",
    "プリウス": "Prius",
    "プリウスα": "Prius Alpha",
    "プリウスPHV": "Prius PHV",
    "プロボックスバン": "Probox Van",
    "ポルテ": "Porte",
    "マークX": "Mark X",
    "ライズ": "Raize",
    "ライトエースバン": "LiteAce Van",
    "ラクティス": "Ractis",
    "ルーミー": "Roomy",
    "レジアスエース": "RegiusAce",
    "ヴィッツ": "Vitz",
    "ヴェルファイア": "Vellfire",
    "ヴォクシー": "Voxy",
    "ウィッシュ": "Wish",
    "ヤリス": "Yaris",
    "ヤリスクロス": "Yaris Cross",
    # Honda
    "アコード": "Accord",
    "アコードハイブリッド": "Accord Hybrid",
    "インサイト": "Insight",
    "オデッセイ": "Odyssey",
    "グレイス": "Grace",
    "シビック": "Civic",
    "シビックタイプR": "Civic Type R",
    "シャトル": "Shuttle",
    "ジェイド": "Jade",
    "ステップワゴン": "Stepwgn",
    "ストリーム": "Stream",
    "バモス": "Vamos",
    "フィット": "Fit",
    "フィットハイブリッド": "Fit Hybrid",
    "フィットシャトルハイブリッド": "Fit Shuttle Hybrid",
    "フリード": "Freed",
    "フリード+": "Freed+",
    "フリードスパイク": "Freed Spike",
    "フリードスパイクハイブリッド": "Freed Spike Hybrid",
    "フリードハイブリッド": "Freed Hybrid",
    "ライフ": "Life",
    "レジェンド": "Legend",
    "ヴェゼル": "Vezel",
    "N-BOXスラッシュ": "N-BOX Slash",
    # Nissan
    "アトラス": "Atlas",
    "キックス": "Kicks",
    "キャラバン": "Caravan",
    "キューブ": "Cube",
    "クリッパー": "Clipper",
    "クリッパートラック": "Clipper Truck",
    "サクラ": "Sakura",
    "ジューク": "Juke",
    "スカイライン": "Skyline",
    "セレナ": "Serena",
    "ティアナ": "Teana",
    "デイズ": "Dayz",
    "デイズルークス": "Dayz Roox",
    "ノート": "Note",
    "ノートオーラ": "Note Aura",
    "フーガ": "Fuga",
    "フーガハイブリッド": "Fuga Hybrid",
    "フェアレディZ": "Fairlady Z",
    "マーチ": "March",
    "モコ": "Moco",
    "ラフェスタハイウェイスター": "Lafesta Highway Star",
    "リーフ": "Leaf",
    "ルークス": "Roox",
    "エクストレイル": "X-Trail",
    "エルグランド": "Elgrand",
    "NV200バネットバン": "NV200 Vanette Van",
    "NV100クリッパー": "NV100 Clipper",
    "NV100クリッパーリオ": "NV100 Clipper Rio",
    "NT100クリッパー": "NT100 Clipper",
    # Suzuki
    "アルト": "Alto",
    "アルトラパン": "Alto Lapin",
    "イグニス": "Ignis",
    "エブリイ": "Every",
    "エブリイワゴン": "Every Wagon",
    "キャリイ": "Carry",
    "クロスビー": "Xbee",
    "ジムニー": "Jimny",
    "スイフト": "Swift",
    "スクラムワゴン": "Scrum Wagon",
    "スペーシア": "Spacia",
    "ソリオ": "Solio",
    "ハスラー": "Hustler",
    "ワゴンR": "Wagon R",
    "ワゴンRスマイル": "Wagon R Smile",
    "MRワゴン": "MR Wagon",
    # Daihatsu
    "アトレーワゴン": "Atrai Wagon",
    "ウェイク": "Wake",
    "キャスト": "Cast",
    "コペン": "Copen",
    "シフォン": "Chiffon",
    "タフト": "Taft",
    "タント": "Tanto",
    "タントエグゼ": "Tanto Exe",
    "トール": "Thor",
    "ハイゼットカーゴ": "Hijet Cargo",
    "ハイゼットトラック": "Hijet Truck",
    "ピクシスエポック": "Pixis Epoch",
    "ピクシスジョイ": "Pixis Joy",
    "ピクシススペース": "Pixis Space",
    "ピクシストラック": "Pixis Truck",
    "ピクシスバン": "Pixis Van",
    "ピクシスメガ": "Pixis Mega",
    "ブーン": "Boon",
    "ミラ": "Mira",
    "ミライース": "Mira e:S",
    "ミラココア": "Mira Cocoa",
    "ミラトコット": "Mira Tocot",
    "ムーヴ": "Move",
    "ムーヴキャンバス": "Move Canbus",
    "ムーヴコンテ": "Move Conte",
    "ロッキー": "Rocky",
    # Mazda
    "アクセラ": "Axela",
    "アクセラスポーツ": "Axela Sport",
    "アテンザ": "Atenza",
    "アテンザワゴン": "Atenza Wagon",
    "キャロル": "Carol",
    "デミオ": "Demio",
    "フレア": "Flair",
    "フレアクロスオーバー": "Flair Crossover",
    "フレアワゴン": "Flair Wagon",
    "プレマシー": "Premacy",
    "ビアンテ": "Biante",
    "ロードスター": "Roadster",
    "ロードスターRF": "Roadster RF",
    "MAZDA3ファストバック": "MAZDA3 Fastback",
    "MAZDA3セダン": "MAZDA3 Sedan",
    "MAZDA6ワゴン": "MAZDA6 Wagon",
    # Subaru
    "インプレッサG4": "Impreza G4",
    "インプレッサXV": "Impreza XV",
    "インプレッサスポーツ": "Impreza Sport",
    "インプレッサハッチバック": "Impreza Hatchback",
    "エクシーガ": "Exiga",
    "エクシーガクロスオーバー7": "Exiga Crossover 7",
    "ジャスティ": "Justy",
    "ステラ": "Stella",
    "フォレスター": "Forester",
    "プレオ": "Pleo",
    "プレオプラス": "Pleo Plus",
    "レヴォーグ": "Levorg",
    "レガシィB4": "Legacy B4",
    "レガシィアウトバック": "Legacy Outback",
    "レガシィツーリングワゴン": "Legacy Touring Wagon",
    # Mitsubishi
    "アウトランダーPHEV": "Outlander PHEV",
    "エクリプスクロス": "Eclipse Cross",
    "デリカD：2": "Delica D:2",
    "デリカD：5": "Delica D:5",
    "デリカミニ": "Delica Mini",
    "パジェロ": "Pajero",
    "ミラージュ": "Mirage",
    "ミニキャブトラック": "Minicab Truck",
    "ミニキャブバン": "Minicab Van",
    "eKカスタム": "eK Custom",
    "eKクロス": "eK Cross",
    "eKクロススペース": "eK Cross Space",
    "eKスペース": "eK Space",
    "eKワゴン": "eK Wagon",
    # Lexus
    "GSハイブリッド": "GS Hybrid",
    "LSハイブリッド": "LS Hybrid",
    "RXハイブリッド": "RX Hybrid",
    # BMW
    "1シリーズ": "1 Series",
    "2シリーズアクティブツアラー": "2 Series Active Tourer",
    "2シリーズグランツアラー": "2 Series Gran Tourer",
    "3シリーズ": "3 Series",
    "3シリーズツーリング": "3 Series Touring",
    "4シリーズクーペ": "4 Series Coupe",
    "5シリーズ": "5 Series",
    "5シリーズツーリング": "5 Series Touring",
    "7シリーズ": "7 Series",
    "M2クーペ": "M2 Coupe",
    # Mercedes-Benz / AMG
    "Aクラス": "A-Class",
    "Aクラスセダン": "A-Class Sedan",
    "Bクラス": "B-Class",
    "Cクラス": "C-Class",
    "Cクラスワゴン": "C-Class Wagon",
    "CLAクラス": "CLA-Class",
    "CLAシューティングブレーク": "CLA Shooting Brake",
    "Eクラス": "E-Class",
    "GLAクラス": "GLA-Class",
    "Sクラス": "S-Class",
    "SLKクラス": "SLK-Class",
    # Volkswagen
    "ゴルフ": "Golf",
    "ゴルフヴァリアント": "Golf Variant",
    "ゴルフトゥーラン": "Golf Touran",
    "ザ・ビートル": "The Beetle",
    "ティグアン": "Tiguan",
    "パサート": "Passat",
    "ポロ": "Polo",
    "アルテオン": "Arteon",
    # Volvo
    "V40クロスカントリー": "V40 Cross Country",
    "V60クロスカントリー": "V60 Cross Country",
    # Renault
    "カングー": "Kangoo",
    "キャプチャー": "Captur",
    "トゥインゴ": "Twingo",
    "メガーヌ": "Megane",
    "ルーテシア": "Lutecia",
    # Fiat / Abarth
    "500(チンクエチェント)": "500",
    "パンダ": "Panda",
    # Peugeot
    "SUV 2008": "SUV 2008",
    # Audi
    "A1スポーツバック": "A1 Sportback",
    "A3スポーツバック": "A3 Sportback",
    "A4アバント": "A4 Avant",
    "A5スポーツバック": "A5 Sportback",
    "A6アバント": "A6 Avant",
    "A7スポーツバック": "A7 Sportback",
    # Jeep
    "グランドチェロキー": "Grand Cherokee",
    "コンパス": "Compass",
    "チェロキー": "Cherokee",
    "ラングラー": "Wrangler",
    "レネゲード": "Renegade",
    # Alfa Romeo
    "ジュリエッタ": "Giulietta",
    # Jaguar
    "Eペイス": "E-Pace",
    # Land Rover
    "レンジローバーイヴォーク": "Range Rover Evoque",
    # Smart
    "フォーフォー": "Forfour",
    # Citroen
    "ベルランゴ": "Berlingo",
    # Ford
    "エクスプローラー": "Explorer",
    # Porsche
    "ボクスター": "Boxster",
    # Maserati (бренд может появиться позже)
    "レヴァンテ": "Levante",
    # Mini
    "ミニ": "Mini",
    "ミニクラブマン": "Mini Clubman",
    "ミニクロスオーバー": "Mini Crossover",
    "ミニコンバーチブル": "Mini Convertible",
    # Общие / OEM
    "パレット": "Palette",
}


def translate_brand(jp: str) -> str | None:
    return BRAND_JP_TO_EN.get(jp)


def translate_color(jp: str) -> str | None:
    """Извлечь базовый цвет из японского названия.

    Сканирует строку посимвольно, возвращает первый найденный базовый цвет.
    Модификаторы (Ｍ=металлик, 真珠=перламутр, 薄/濃/深) пропускаются автоматически.
    """
    for char in jp:
        if char in _BASE_COLOR_MAP:
            return _BASE_COLOR_MAP[char]
    # 真珠 без базового цвета (真珠, 真珠Ｍ, 真珠III)
    if "真珠" in jp:
        return "Pearl"
    return None


def translate_model(jp: str) -> str | None:
    """Перевести модель JP → EN.

    Чисто латинские названия (N-BOX, CX-5, 86) возвращаются как есть.
    Для катаканы/смешанных — поиск в статическом маппинге.
    None если не найдена.
    """
    if jp.isascii():
        return jp
    return MODEL_JP_TO_EN.get(jp)
