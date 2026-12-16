# DryScala 2.1.0 measurement record

The [report](disclosed.md) explains selection and review. The runner recorded plain and checked wall times in milliseconds. We added the pinned roots and review labels. The separate methods-only scan reproduced the exact ordered subsequence excluding literal codes. The original eight modules matched the [2.0.0 record](benchmark-runs.md) for source counts and findings. Their original timings have not been reused in the new totals.

```json
{
  "java": [
    "openjdk version \"21.0.13.1\" 2026-11-17 LTS",
    "OpenJDK Runtime Environment Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS)",
    "OpenJDK 64-Bit Server VM Temurin-21.0.13.1+2 (build 21.0.13.1+2-LTS, mixed mode, sharing)"
  ],
  "os": "Linux",
  "arch": "x86_64",
  "scala": "3.3.7",
  "dryscala": "2.1.0",
  "sha256": "c224fe30d977e61c1ee15907a905ad7a7b8aefdc433d9fdd89e6453587b847af",
  "modules": {
    "ssbudget": {
      "files": 36,
      "lines": 3561,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 45764.945,
          "dryscala": 43361.419
        },
        {
          "dryscala": 45522.917,
          "plain": 45053.509
        },
        {
          "plain": 41458.665,
          "dryscala": 39864.481
        },
        {
          "dryscala": 41679.674,
          "plain": 41793.554
        }
      ],
      "plain_median_ms": 43423.5315,
      "dryscala_median_ms": 42520.5465,
      "overhead_percent": -2.08,
      "findings": [
        "ssbudget/shared/api/BankingDto.scala:77:6 [DRY104] Duplicate String constant. Review reuse of ssbudget.shared.api.MonthFilter.All.",
        "ssbudget/shared/model/CategoryBudgetType.scala:77:23 [DRY211] Embedded calculation matches ssbudget.shared.api.PeriodSummary.saved (PeriodDto.scala:58:7). Review ssbudget.shared.api.PeriodSummary.saved(spentBefore, moved)."
      ],
      "methods_only_count": 1,
      "candidate_locations": [],
      "repo": "Krever/ssbudget",
      "revision": "cb25032e90444d983b776ddbc165844acc21e735",
      "root": "shared/src/main/scala/"
    },
    "jig": {
      "files": 11,
      "lines": 1397,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 7957.925,
          "dryscala": 8423.095
        },
        {
          "dryscala": 8544.488,
          "plain": 9027.824
        },
        {
          "plain": 7898.764,
          "dryscala": 7406.762
        },
        {
          "dryscala": 8497.907,
          "plain": 8896.328
        }
      ],
      "plain_median_ms": 8427.1265,
      "dryscala_median_ms": 8460.501,
      "overhead_percent": 0.4,
      "findings": [
        "package.scala:41:55 [DRY201] Same typed body as machinespir.it.jig.read.apply.$anonfun (package.scala:33:58) after renaming. Review reuse.",
        "package.scala:49:59 [DRY201] Same typed body as machinespir.it.jig.read.apply.$anonfun (package.scala:33:58) after renaming. Review reuse."
      ],
      "methods_only_count": 2,
      "candidate_locations": [
        "package.scala:41",
        "package.scala:49"
      ],
      "repo": "lbialy/jig",
      "revision": "3d25d6172a3abdf857f2118db74bc10f3afa323b",
      "root": "."
    },
    "stretto-core": {
      "files": 9,
      "lines": 610,
      "cpu_affinity": [
        6,
        7,
        8
      ],
      "pairs_ms": [
        {
          "plain": 7015.977,
          "dryscala": 6890.004
        },
        {
          "dryscala": 6294.043,
          "plain": 6813.827
        },
        {
          "plain": 6327.717,
          "dryscala": 6188.058
        },
        {
          "dryscala": 7183.559,
          "plain": 7025.055
        }
      ],
      "plain_median_ms": 6914.902,
      "dryscala_median_ms": 6592.023499999999,
      "overhead_percent": -4.67,
      "findings": [],
      "methods_only_count": 0,
      "candidate_locations": [],
      "repo": "clawdano/stretto",
      "revision": "004e68de5797e17d8a9732cfcd01da036b9edd1a",
      "root": "modules/core/src/main/scala/"
    },
    "stretto-kes": {
      "files": 1,
      "lines": 209,
      "cpu_affinity": [
        6,
        7,
        8
      ],
      "pairs_ms": [
        {
          "plain": 3793.944,
          "dryscala": 3927.001
        },
        {
          "dryscala": 3911.286,
          "plain": 3975.753
        },
        {
          "plain": 3679.789,
          "dryscala": 3453.58
        },
        {
          "dryscala": 3391.219,
          "plain": 4002.278
        }
      ],
      "plain_median_ms": 3884.8485,
      "dryscala_median_ms": 3682.433,
      "overhead_percent": -5.21,
      "findings": [],
      "methods_only_count": 0,
      "candidate_locations": [],
      "repo": "clawdano/stretto",
      "revision": "004e68de5797e17d8a9732cfcd01da036b9edd1a",
      "root": "modules/kes/src/main/scala/"
    },
    "stretto-ledger": {
      "files": 6,
      "lines": 620,
      "cpu_affinity": [
        6,
        7,
        8
      ],
      "pairs_ms": [
        {
          "plain": 5291.402,
          "dryscala": 5375.441
        },
        {
          "dryscala": 5168.169,
          "plain": 5361.464
        },
        {
          "plain": 6401.571,
          "dryscala": 6243.941
        },
        {
          "dryscala": 6820.259,
          "plain": 6574.207
        }
      ],
      "plain_median_ms": 5881.5175,
      "dryscala_median_ms": 5809.691,
      "overhead_percent": -1.22,
      "findings": [],
      "methods_only_count": 0,
      "candidate_locations": [],
      "repo": "clawdano/stretto",
      "revision": "004e68de5797e17d8a9732cfcd01da036b9edd1a",
      "root": "modules/ledger/src/main/scala/"
    },
    "stretto-consensus": {
      "files": 7,
      "lines": 789,
      "cpu_affinity": [
        6,
        7,
        8
      ],
      "pairs_ms": [
        {
          "plain": 6293.024,
          "dryscala": 5848.473
        },
        {
          "dryscala": 5918.209,
          "plain": 5753.145
        },
        {
          "plain": 5375.688,
          "dryscala": 5560.435
        },
        {
          "dryscala": 5553.533,
          "plain": 5220.328
        }
      ],
      "plain_median_ms": 5564.4165,
      "dryscala_median_ms": 5704.454,
      "overhead_percent": 2.52,
      "findings": [
        "stretto/consensus/ChainSelection.scala:67:81 [DRY101] Hardcoded Long literal. Review reuse of stretto.consensus.ConsensusState.MainnetK.",
        "stretto/consensus/ChainSelection.scala:78:67 [DRY101] Hardcoded Long literal. Review reuse of stretto.consensus.ConsensusState.MainnetK.",
        "stretto/consensus/HeaderValidation.scala:28:33 [DRY101] Hardcoded Long literal. Review reuse of stretto.consensus.ConsensusState.MainnetStabilityWindow."
      ],
      "methods_only_count": 0,
      "candidate_locations": [
        "ChainSelection.scala:67",
        "ChainSelection.scala:78"
      ],
      "repo": "clawdano/stretto",
      "revision": "004e68de5797e17d8a9732cfcd01da036b9edd1a",
      "root": "modules/consensus/src/main/scala/"
    },
    "scalex": {
      "files": 1,
      "lines": 2660,
      "cpu_affinity": [
        6,
        7,
        8
      ],
      "pairs_ms": [
        {
          "plain": 10010.052,
          "dryscala": 9456.996
        },
        {
          "dryscala": 9488.45,
          "plain": 9426.94
        },
        {
          "plain": 8818.651,
          "dryscala": 10633.314
        },
        {
          "dryscala": 9127.312,
          "plain": 9615.578
        }
      ],
      "plain_median_ms": 9521.259,
      "dryscala_median_ms": 9472.723,
      "overhead_percent": -0.51,
      "findings": [
        "scalex.scala:221:36 [DRY201] Same typed body as extractSymbols.visit.ret.$anonfun (scalex.scala:213:33) after renaming. Review reuse.",
        "scalex.scala:284:38 [DRY201] Same typed body as extractSymbols.visit.ret.$anonfun (scalex.scala:213:33) after renaming. Review reuse.",
        "scalex.scala:291:42 [DRY201] Same typed body as extractSymbols.visit.ret.$anonfun (scalex.scala:213:33) after renaming. Review reuse.",
        "scalex.scala:299:42 [DRY201] Same typed body as extractSymbols.visit.ret.$anonfun (scalex.scala:213:33) after renaming. Review reuse.",
        "scalex.scala:519:37 [DRY201] Same typed body as extractBody.extractFromTree.$anonfun (scalex.scala:509:36) after renaming. Review reuse.",
        "scalex.scala:787:39 [DRY201] Same typed body as extractSymbols.pkg.$anonfun (scalex.scala:166:40) after renaming. Review reuse.",
        "scalex.scala:922:34 [DRY201] Same typed body as IndexPersistence.save.$anonfun.$anonfun.$anonfun (scalex.scala:920:31) after renaming. Review reuse.",
        "scalex.scala:927:28 [DRY201] Same typed body as IndexPersistence.save.$anonfun.$anonfun.$anonfun (scalex.scala:920:31) after renaming. Review reuse.",
        "scalex.scala:983:52 [DRY201] Same typed body as IndexPersistence.load.parents.$anonfun (scalex.scala:981:55) after renaming. Review reuse.",
        "scalex.scala:989:52 [DRY201] Same typed body as IndexPersistence.load.parents.$anonfun (scalex.scala:981:55) after renaming. Review reuse.",
        "scalex.scala:1311:44 [DRY211] Embedded calculation matches WorkspaceIndex.findDefinition (scalex.scala:1156:7). Review findDefinition(name).",
        "scalex.scala:1424:35 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:1429:32 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:1434:32 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:1463:32 [DRY201] Same typed body as formatRef.alias.$anonfun (scalex.scala:1458:33) after renaming. Review reuse.",
        "scalex.scala:1592:53 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:1605:48 [DRY201] Same typed body as runCommand.arr.$anonfun (scalex.scala:1572:49) after renaming. Review reuse.",
        "scalex.scala:1613:44 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1580:45) after renaming. Review reuse.",
        "scalex.scala:1625:53 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:1628:48 [DRY201] Same typed body as runCommand.arr.$anonfun (scalex.scala:1572:49) after renaming. Review reuse.",
        "scalex.scala:1636:44 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1580:45) after renaming. Review reuse.",
        "scalex.scala:1730:53 [DRY201] Same typed body as runCommand.filterRefs.$anonfun (scalex.scala:1649:46) after renaming. Review reuse.",
        "scalex.scala:1733:48 [DRY201] Same typed body as runCommand.jRef.$anonfun (scalex.scala:1523:12) after renaming. Review reuse.",
        "scalex.scala:1751:36 [DRY201] Same typed body as runCommand.arr.$anonfun (scalex.scala:1572:49) after renaming. Review reuse.",
        "scalex.scala:1757:32 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1580:45) after renaming. Review reuse.",
        "scalex.scala:1765:48 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:1773:44 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1544:51) after renaming. Review reuse.",
        "scalex.scala:1778:51 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:1782:45 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1544:51) after renaming. Review reuse.",
        "scalex.scala:1794:53 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:1797:48 [DRY201] Same typed body as runCommand.arr.$anonfun (scalex.scala:1572:49) after renaming. Review reuse.",
        "scalex.scala:1804:44 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1580:45) after renaming. Review reuse.",
        "scalex.scala:1834:43 [DRY201] Same typed body as runCommand.fmtRef.$anonfun (scalex.scala:1644:40) after renaming. Review reuse.",
        "scalex.scala:1835:23 [DRY201] Same typed body as runCommand.fmtRef.$anonfun (scalex.scala:1645:20) after renaming. Review reuse.",
        "scalex.scala:1846:47 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:1865:70 [DRY201] Same typed body as runCommand.defs.$anonfun (scalex.scala:1845:58) after renaming. Review reuse.",
        "scalex.scala:1919:51 [DRY201] Same typed body as runCommand.$anonfun.$anonfun (scalex.scala:1909:51) after renaming. Review reuse.",
        "scalex.scala:1934:47 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:1943:62 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:2011:34 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:2050:47 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:2062:37 [DRY201] Same typed body as runCommand.filesToSearch.$anonfun (scalex.scala:2060:52) after renaming. Review reuse.",
        "scalex.scala:2264:47 [DRY201] Same typed body as runCommand.$anonfun (scalex.scala:1569:54) after renaming. Review reuse.",
        "scalex.scala:2290:38 [DRY201] Same typed body as jsonSymbol.parents.$anonfun (scalex.scala:1423:33) after renaming. Review reuse.",
        "scalex.scala:2294:42 [DRY201] Same typed body as runCommand.arr.$anonfun (scalex.scala:1572:49) after renaming. Review reuse.",
        "scalex.scala:2326:38 [DRY201] Same typed body as runCommand.nodeJson.file.$anonfun (scalex.scala:2179:41) after renaming. Review reuse.",
        "scalex.scala:2331:38 [DRY201] Same typed body as runCommand.nodeJson.file.$anonfun (scalex.scala:2179:41) after renaming. Review reuse.",
        "scalex.scala:2406:44 [DRY201] Same typed body as runCommand.$anonfun.currentSyms.$anonfun (scalex.scala:2405:53) after renaming. Review reuse."
      ],
      "methods_only_count": 48,
      "candidate_locations": [
        "scalex.scala:221",
        "scalex.scala:284",
        "scalex.scala:291",
        "scalex.scala:299",
        "scalex.scala:787",
        "scalex.scala:922",
        "scalex.scala:927",
        "scalex.scala:983",
        "scalex.scala:989",
        "scalex.scala:1311",
        "scalex.scala:1424",
        "scalex.scala:1429",
        "scalex.scala:1434",
        "scalex.scala:1765",
        "scalex.scala:1778",
        "scalex.scala:1919",
        "scalex.scala:1943",
        "scalex.scala:2011",
        "scalex.scala:2290",
        "scalex.scala:2326",
        "scalex.scala:2331"
      ],
      "repo": "nguyenyou/scalex",
      "revision": "9208dba9ac31f3ac7cebddefa5510bfcf29226f5",
      "root": "."
    },
    "expense-common": {
      "files": 18,
      "lines": 366,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 4816.09,
          "dryscala": 5509.285
        },
        {
          "dryscala": 5016.29,
          "plain": 4967.985
        },
        {
          "plain": 5066.468,
          "dryscala": 4905.333
        },
        {
          "dryscala": 4865.419,
          "plain": 5122.677
        }
      ],
      "plain_median_ms": 5017.2265,
      "dryscala_median_ms": 4960.8115,
      "overhead_percent": -1.12,
      "findings": [
        "net/wiringbits/common/models/SavingsGoalName.scala:10:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.common.models.MerchantName.MaxLength.",
        "net/wiringbits/common/models/SubscriptionDescription.scala:10:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.common.models.CategoryDescription.MaxLength.",
        "net/wiringbits/common/models/SubscriptionExtraChargeLabel.scala:10:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.common.models.MerchantName.MaxLength."
      ],
      "methods_only_count": 0,
      "candidate_locations": [],
      "repo": "AlexITC/expense-tracker",
      "revision": "4e62016de7223d1331bba9301358bedcbe8e85e0",
      "root": "lib/common/shared/src/main/scala/"
    },
    "expense-api": {
      "files": 151,
      "lines": 6745,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 54790.891,
          "dryscala": 59724.509
        },
        {
          "dryscala": 55806.896,
          "plain": 51776.549
        },
        {
          "plain": 50929.348,
          "dryscala": 52200.559
        },
        {
          "dryscala": 50930.412,
          "plain": 54762.821
        }
      ],
      "plain_median_ms": 53269.685,
      "dryscala_median_ms": 54003.7275,
      "overhead_percent": 1.38,
      "findings": [
        "net/wiringbits/api/utils/BankStatementDraftLimits.scala:9:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxTxnTypeLength.",
        "net/wiringbits/api/utils/BankStatementDraftLimits.scala:12:25 [DRY101] Hardcoded Int literal. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountFractionDigits.",
        "net/wiringbits/api/utils/BankStatementDraftLimits.scala:13:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxDescriptionLength.",
        "net/wiringbits/api/utils/DateAmountMatcher.scala:79:34 [DRY201] Same typed body as net.wiringbits.api.utils.DateAmountMatcher.eligiblePairs.byDate.$anonfun (DateAmountMatcher.scala:78:46) after renaming. Review reuse.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:20:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxCurrencyLength.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:23:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxDescriptionLength.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:26:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxDescriptionLength.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:29:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountFractionDigits.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:30:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountIntegerDigits.",
        "net/wiringbits/api/utils/ImportRuleMatcher.scala:116:74 [DRY101] Hardcoded Int literal. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountFractionDigits.",
        "net/wiringbits/api/utils/SubscriptionReconciler.scala:241:16 [DRY201] Same typed body as net.wiringbits.api.utils.SubscriptionReconciler.reconcile.$anonfun.$anonfun.$anonfun.$anonfun (SubscriptionReconciler.scala:101:23) after renaming. Review reuse.",
        "net/wiringbits/api/utils/SubscriptionValidator.scala:9:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountFractionDigits.",
        "net/wiringbits/api/utils/SubscriptionValidator.scala:10:6 [DRY104] Duplicate Int constant. Review reuse of net.wiringbits.api.utils.BankStatementDraftLimits.MaxAmountIntegerDigits.",
        "net/wiringbits/api/utils/SubscriptionValidator.scala:87:6 [DRY201] Same typed body as net.wiringbits.api.utils.SubscriptionValidator.validateExtraChargeAmount (SubscriptionValidator.scala:83:7) after renaming. Review reuse."
      ],
      "methods_only_count": 3,
      "candidate_locations": [
        "DateAmountMatcher.scala:79",
        "ImportRuleMatcher.scala:29",
        "ImportRuleMatcher.scala:30",
        "SubscriptionReconciler.scala:241",
        "SubscriptionValidator.scala:9",
        "SubscriptionValidator.scala:10"
      ],
      "repo": "AlexITC/expense-tracker",
      "revision": "4e62016de7223d1331bba9301358bedcbe8e85e0",
      "root": "lib/api/shared/src/main/scala/"
    },
    "sge-graphs": {
      "files": 25,
      "lines": 2525,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 4946.376,
          "dryscala": 5810.877
        },
        {
          "dryscala": 4943.673,
          "plain": 5871.757
        },
        {
          "plain": 5671.184,
          "dryscala": 5770.801
        },
        {
          "dryscala": 5738.743,
          "plain": 4674.692
        }
      ],
      "plain_median_ms": 5308.780000000001,
      "dryscala_median_ms": 5754.772000000001,
      "overhead_percent": 8.4,
      "findings": [
        "sge/graphs/Graph.scala:92:30 [DRY211] Embedded calculation matches sge.graphs.Graph.getNode (Graph.scala:302:23). Review getNode(v).",
        "sge/graphs/Graph.scala:159:20 [DRY201] Same typed body as sge.graphs.Graph.removeEdge (Graph.scala:156:7) after renaming. Review reuse.",
        "sge/graphs/Graph.scala:267:6 [DRY201] Same typed body as sge.graphs.Graph.vertices.$anon.knownSize (Graph.scala:260:18) after renaming. Review reuse.",
        "sge/graphs/Graph.scala:306:17 [DRY201] Same typed body as sge.graphs.Graph.vertices.$anon.knownSize (Graph.scala:260:18) after renaming. Review reuse.",
        "sge/graphs/internal/InternalArray.scala:114:14 [DRY201] Same typed body as sge.graphs.internal.InternalArray.resize (InternalArray.scala:109:25) after renaming. Review reuse.",
        "sge/graphs/internal/InternalArray.scala:193:15 [DRY201] Same typed body as sge.graphs.internal.InternalArray.size (InternalArray.scala:29:16) after renaming. Review reuse."
      ],
      "methods_only_count": 6,
      "candidate_locations": [
        "Graph.scala:92",
        "Graph.scala:159",
        "InternalArray.scala:114"
      ],
      "repo": "kubuszok/sge",
      "revision": "bb9c561cfa8350b4d55b3e7b48484a10b9280bad",
      "root": "sge-extension/graphs/src/main/scala/"
    }
  }
}
```
