"""Pinned GitHub inputs. Paths end at a single production source root."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    repo: str
    revision: str
    digest: str

    @property
    def prefix(self):
        return f"{self.repo.split('/')[1]}-{self.revision}"

    @property
    def url(self):
        return f"https://codeload.github.com/{self.repo}/tar.gz/{self.revision}"


@dataclass(frozen=True)
class Module:
    source: Snapshot
    root: str
    count: int
    requires: tuple = ()


MUNIT = Snapshot("scalameta/munit", "bdba0b423fb14583152f7a261ec49ff2c1a399e9",
                 "05dd3f2f1ebbb6f6d8138f8c1cd19300462c40635f4e52dcfbeaeae6c3c83858")
BUDGET = Snapshot("Krever/ssbudget", "cb25032e90444d983b776ddbc165844acc21e735",
                  "e2456e3f7f85401674e74677ef5df586c0ef6f366eb76dc6b2a45b06b100522f")
EXPENSE = Snapshot("AlexITC/expense-tracker", "4e62016de7223d1331bba9301358bedcbe8e85e0",
                   "7f2da585f21af3fbf47268fe1132d268f64af458da6347bf6cc2adb97b498a73")
JIG = Snapshot("lbialy/jig", "3d25d6172a3abdf857f2118db74bc10f3afa323b",
               "ca0cf2d9f4eafdab954d531314b62fe513e625320969e89922461cac14dbcfc0")
STRETTO = Snapshot("clawdano/stretto", "004e68de5797e17d8a9732cfcd01da036b9edd1a",
                   "c35a2a4457471eb967b1b0fa80f4a6747333240f436bf24c67b579da38ee1f19")
SCALEX = Snapshot("nguyenyou/scalex", "9208dba9ac31f3ac7cebddefa5510bfcf29226f5",
                  "e57f48b9166c27a7c46ef65ad74caaa86e249c4d52338908ffc0cb841ceb4dc7")
SGE = Snapshot("kubuszok/sge", "bb9c561cfa8350b4d55b3e7b48484a10b9280bad",
               "6b9c92cad833b94ff16d2b8ef281dc02d2f8c5bbeb562ce7be226b37cba427e5")

GITHUB = {
    "munit-diff": Module(MUNIT, "munit-diff/shared/src/main/scala/", 15),
    "ssbudget": Module(BUDGET, "shared/src/main/scala/", 36),
    "jig": Module(JIG, "", 11),
    "stretto-core": Module(STRETTO, "modules/core/src/main/scala/", 9),
    "stretto-kes": Module(STRETTO, "modules/kes/src/main/scala/", 1),
    "stretto-ledger": Module(STRETTO, "modules/ledger/src/main/scala/", 6, ("stretto-core",)),
    "stretto-consensus": Module(STRETTO, "modules/consensus/src/main/scala/", 7,
                                ("stretto-core", "stretto-kes", "stretto-ledger")),
    "expense-common": Module(EXPENSE, "lib/common/shared/src/main/scala/", 18),
    "expense-api": Module(EXPENSE, "lib/api/shared/src/main/scala/", 151, ("expense-common",)),
    "scalex": Module(SCALEX, "", 1),
    "sge-graphs": Module(SGE, "sge-extension/graphs/src/main/scala/", 25),
}

# Minimal pinned external classpaths for these roots on Scala 3.3.7.
LIBRARIES = {
    SCALEX: [
        ("org.scalameta", "common_2.13", "4.15.2", "309d134ba017a7a69acc65ec0f157ba99ab753dee259d403088b2f6867c6f5f7"),
        ("com.google.guava", "guava", "33.5.0-jre", "1e301f0c52ac248b0b14fdc3d12283c77252d4d6f48521d572e7d8c4c2cc4ac7"),
        ("org.scalameta", "io_2.13", "4.15.2", "5c2814d9d1f54b734775fe5cd11fddaeb6bc2ee77110915b3c3ceef4825e107b"),
        ("org.scalameta", "parsers_3", "4.15.2", "6c5445c7a193d5e0270d0de31ca2a285adc0e114dd7e3ffdf5f79d02fa06c510"),
        ("org.scalameta", "scalameta_3", "4.15.2", "76484476944a7d229babd8d08269768221d01a33ea42b3681efbb2a747936795"),
        ("org.scalameta", "trees_2.13", "4.15.2", "a018de3bb3fda248e1e5b0677c43859771f9292bb79e6066e86239fa905ef7c5"),
    ],
    BUDGET: [
        ("org.typelevel", "cats-core_3", "2.13.0", "e2abfcdfe041ce08d8407412b09d55eb33eb85655c22c9c8815712d3aad633c6"),
        ("org.typelevel", "cats-kernel_3", "2.13.0", "a6afaad274e2a0fbbd189bfe3a0e91810bd562745573995011943427ea489040"),
        ("io.circe", "circe-core_3", "0.14.17", "5eacf56f257d76f4b6660b3798960ad6beae459c1d0abbe7ca3107f2d5d60464"),
        ("io.circe", "circe-generic_3", "0.14.15", "72705ae5501ab0243db7af972498f8373bbf608fb2a7ba5e650c78ff86799ace"),
        ("io.circe", "circe-jawn_3", "0.14.15", "02f43a1743d87d5c90eaea426c13e25f6f0a1b8724fe6e389031e7c51c619bb3"),
        ("io.circe", "circe-numbers_3", "0.14.17", "9a018e1178b76be34a979924f1f9ca1f9a57eed28e434eb511ffeeb54b59650b"),
        ("io.circe", "circe-parser_3", "0.14.15", "0f4b3806f57bf08a882f31b3bc372e3e3e62adc9e9c31c2b3c78d1607259e2bf"),
        ("com.softwaremill.sttp.shared", "core_3", "1.5.0", "0243d45f002bb762d8707f0862f891a7b64c662ade5d9906b50a9d873c9efc1c"),
        ("com.softwaremill.sttp.model", "core_3", "1.7.17", "8111b35f37b45e09efcc22eab821a369ac44a2e3411b0090c3c4ad9397c7c8fe"),
        ("org.typelevel", "jawn-parser_3", "1.6.0", "7eda53af568b548938472ca55d235c310f9fcf5262c1e4847185ce6655aa6cd1"),
        ("com.softwaremill.magnolia1_3", "magnolia_3", "1.3.18", "24b7ebd584f9f0b0cd7cadc2401462833d6b6ef25fc7eda7bfa92ad7ffa7242b"),
        ("com.softwaremill.sttp.tapir", "tapir-core_3", "1.11.50", "c1038665f8d5f1702456195c0219448ceaaa3bfd20bb7fe5537beda201b6efa0"),
        ("com.softwaremill.sttp.tapir", "tapir-json-circe_3", "1.11.50", "825d68f160e172329f002e961df012979112e682dcdc1adab118f62a1d8367a6"),
        ("com.softwaremill.sttp.shared", "ws_3", "1.5.0", "7ab85cad1953ac96c9158116b8564b029705204e0a68c29dde1f72ef0d04e838"),
    ],
    EXPENSE: [
        ("com.fasterxml.jackson.core", "jackson-annotations", "2.14.3", "ea1b3a9ec60a353f4d7e78559c7140abb9bcf71b31456e9d57c8289f7cf397f1"),
        ("com.fasterxml.jackson.core", "jackson-core", "2.14.3", "7ee2debad3c002e97b28b84d5f1b2044a38e780abb673948238f5bc656e2fe44"),
        ("com.fasterxml.jackson.core", "jackson-databind", "2.14.3", "ef0694046dc86e8a601e69efef24cda88a85773aaf012f5b9b1167d6f2e7de45"),
        ("com.fasterxml.jackson.datatype", "jackson-datatype-jdk8", "2.14.3", "174dff10d8b8a762354401346317be3844f31f807a68eb72ce2b287ca273f4a4"),
        ("com.fasterxml.jackson.datatype", "jackson-datatype-jsr310", "2.14.3", "0b1b6d0267f939fe1c2d3167d33176a0b9f8c9b38444787d281e846beddf9ad6"),
        ("com.softwaremill.magnolia1_3", "magnolia_3", "1.3.18", "24b7ebd584f9f0b0cd7cadc2401462833d6b6ef25fc7eda7bfa92ad7ffa7242b"),
        ("com.softwaremill.sttp.client3", "core_3", "3.11.0", "d452180bf7e8ca88f7f462fabd21f10cde1a00ed9aac773e87965b4722a4d82f"),
        ("com.softwaremill.sttp.model", "core_3", "1.7.17", "8111b35f37b45e09efcc22eab821a369ac44a2e3411b0090c3c4ad9397c7c8fe"),
        ("com.softwaremill.sttp.shared", "core_3", "1.5.1", "817e6b8213d1dc45966138a3f204bf64811bbe7782940453e514bd7004d49fae"),
        ("com.softwaremill.sttp.shared", "ws_3", "1.5.1", "8e30a791bd89c100f4b28445916ba47e3180052fd71c39f10fd240e1b31828b3"),
        ("com.softwaremill.sttp.tapir", "tapir-client_3", "1.13.19", "9caf787b5ed07e18ae6d5c71b5c71c480277e3a7b5b4d760a2c4918c4195641b"),
        ("com.softwaremill.sttp.tapir", "tapir-core_3", "1.13.19", "6cbc574f0a2f6ddd638553ea34129d40bc3d280af50240d2b3904f92703ded16"),
        ("com.softwaremill.sttp.tapir", "tapir-json-play_3", "1.13.19", "068c1eb1382740331791aaac839e65ee9637094dbc1fd1c0fe1eab96082b8c9d"),
        ("com.softwaremill.sttp.tapir", "tapir-sttp-client_3", "1.13.19", "0dd694ee2c369f0f9cc0d392b18c22b59ca8b0a55f7faacfcd88b239773eb60d"),
        ("net.wiringbits", "webapp-common_3", "0.7.2", "faf331bdab6301e4a399e30432248697d797b12889b7f660e9d78591d722dfc2"),
        ("org.playframework", "play-functional_3", "3.0.6", "1c8df62cf16720fefe7c630e207993039d842cb47ee5a36f4b4ea4f602a8a4c1"),
        ("org.playframework", "play-json_3", "3.0.6", "a980e7fa989f497bac8fa33eac8898b438801ae525f7112b60a07aeaf78f98e9"),
    ],
    JIG: [
        ("org.ekrich", "sconfig_3", "1.9.0", "d3f4fd51b159a3f45a69b87e3d430c75cc59cc73c013cd8d156b681289dad7a4"),
    ],
    STRETTO: [
        ("org.scodec", "scodec-bits_3", "1.1.37", "8f7c1358ad854d82754639b4d6df8cb60d172ef2c8d882cc6af6675e1ede0564"),
        ("org.bouncycastle", "bcprov-jdk18on", "1.80", "e8ad209f8c58d291a37ca9750e9e9fac60596956c983e49dd8282381dd8b3249"),
        ("net.java.dev.jna", "jna", "5.16.0", "3f5233589a799eb66dc2969afa3433fb56859d3d787c58b9bc7dd9e86f0a250c"),
    ],
}
