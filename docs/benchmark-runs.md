# DryScala 2.0.0 measurement record

See the [method and review notes](benchmarks.md) before interpreting these numbers. The paired times are milliseconds, in execution order. Every measured pair has a plain compile and a compile with the default checks. The two untimed scans supply `v1_count` and `methods_only_count`. The review labels in `candidate_locations` are source-level judgments by OpenAI Codex.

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
  "dryscala": "2.0.0",
  "sha256": "43cfe7edc286a0beecf95a0fc419504e9bad1bc439b902752d825572aa7610c4",
  "modules": {
    "cats-kernel_2.13-2.3.0-sources.jar": {
      "files": 93,
      "lines": 7510,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 23509.581,
          "dryscala": 20768.459
        },
        {
          "dryscala": 22422.303,
          "plain": 20672.361
        },
        {
          "plain": 21420.739,
          "dryscala": 22716.66
        },
        {
          "dryscala": 21571.476,
          "plain": 20443.958
        }
      ],
      "plain_median_ms": 21046.550000000003,
      "dryscala_median_ms": 21996.889499999997,
      "overhead_percent": 4.52,
      "findings": [
        "cats/kernel/instances/BooleanInstances.scala:25:8 [DRY211] Embedded calculation matches cats.kernel.instances.BooleanOrder.eqv (BooleanInstances.scala:27:16). Review eqv(x, y).",
        "cats/kernel/instances/BooleanInstances.scala:31:56 [DRY211] Embedded calculation matches cats.kernel.instances.BooleanOrder.eqv (BooleanInstances.scala:27:16). Review eqv(x, y).",
        "cats/kernel/instances/BooleanInstances.scala:32:56 [DRY211] Embedded calculation matches cats.kernel.instances.BooleanOrder.eqv (BooleanInstances.scala:27:16). Review eqv(x, y).",
        "cats/kernel/instances/IntInstances.scala:32:8 [DRY211] Embedded calculation matches cats.kernel.instances.IntOrder.lt (IntInstances.scala:38:16). Review lt(x, y).",
        "cats/kernel/instances/IntInstances.scala:32:27 [DRY211] Embedded calculation matches cats.kernel.instances.IntOrder.gt (IntInstances.scala:36:16). Review gt(x, y).",
        "cats/kernel/instances/ListInstances.scala:98:10 [DRY201] Same typed body as cats.kernel.instances.ListMonoid.empty (ListInstances.scala:87:7) after renaming. Review reuse.",
        "cats/kernel/instances/ListInstances.scala:102:50 [DRY201] Same typed body as cats.kernel.instances.ListMonoid.reverse.$anon.combine (ListInstances.scala:99:11) after renaming. Review reuse.",
        "cats/kernel/instances/LongInstances.scala:35:8 [DRY211] Embedded calculation matches cats.kernel.instances.LongOrder.lt (LongInstances.scala:41:16). Review lt(x, y).",
        "cats/kernel/instances/LongInstances.scala:35:27 [DRY211] Embedded calculation matches cats.kernel.instances.LongOrder.gt (LongInstances.scala:39:16). Review gt(x, y).",
        "cats/kernel/instances/StringInstances.scala:27:6 [DRY201] Same typed body as cats.kernel.instances.StringLowerBounded.minBound (StringInstances.scala:11:16) after renaming. Review reuse."
      ],
      "v1_count": 16,
      "methods_only_count": 10,
      "candidate_locations": [
        "ListInstances.scala:102"
      ]
    },
    "core_3-4.0.27-sources.jar": {
      "files": 101,
      "lines": 8415,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 17209.053,
          "dryscala": 16304.132
        },
        {
          "dryscala": 15830.226,
          "plain": 16137.999
        },
        {
          "plain": 15497.65,
          "dryscala": 15222.925
        },
        {
          "dryscala": 15843.582,
          "plain": 16684.873
        }
      ],
      "plain_median_ms": 16411.436,
      "dryscala_median_ms": 15836.904,
      "overhead_percent": -3.5,
      "findings": [
        "sttp/client4/SpecifyAuthScheme.scala:15:14 [DRY211] Embedded calculation matches sttp.client4.SpecifyAuthScheme.basicToken (SpecifyAuthScheme.scala:18:7). Review basicToken(c).",
        "sttp/client4/httpclient/HttpClientSyncBackend.scala:157:15 [DRY201] Same typed body as sttp.client4.httpclient.HttpClientFutureBackend.addOnEndCallbackToBody (HttpClientFutureBackend.scala:86:26) after renaming. Review reuse.",
        "sttp/client4/httpurlconnection/HttpURLConnectionBackend.scala:285:27 [DRY201] Same typed body as sttp.client4.httpclient.HttpClientFutureBackend.cancelLowLevelBody (HttpClientFutureBackend.scala:79:26) after renaming. Review reuse.",
        "sttp/client4/requestBody.scala:62:15 [DRY201] Same typed body as sttp.client4.NoBody.defaultContentType (requestBody.scala:21:16) after renaming. Review reuse."
      ],
      "v1_count": 47,
      "methods_only_count": 4,
      "candidate_locations": [
        "SpecifyAuthScheme.scala:15"
      ]
    },
    "jawn-parser_2.13-1.0.0-sources.jar": {
      "files": 14,
      "lines": 1711,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 5847.127,
          "dryscala": 6513.065
        },
        {
          "dryscala": 6388.313,
          "plain": 5690.401
        },
        {
          "plain": 5766.967,
          "dryscala": 6269.311
        },
        {
          "dryscala": 6227.231,
          "plain": 6095.323
        }
      ],
      "plain_median_ms": 5807.0470000000005,
      "dryscala_median_ms": 6328.812,
      "overhead_percent": 8.99,
      "findings": [
        "jawn/AsyncParser.scala:275:18 [DRY101] Hardcoded Int literal. Review reuse of org.typelevel.jawn.ChannelParser.DefaultBufferSize.",
        "jawn/ByteBufferParser.scala:35:54 [DRY211] Embedded calculation matches org.typelevel.jawn.ByteBufferParser.byte (ByteBufferParser.scala:34:29). Review byte(i).",
        "jawn/ChannelParser.scala:12:42 [DRY101] Hardcoded Int literal. Review reuse of org.typelevel.jawn.ChannelParser.DefaultBufferSize."
      ],
      "v1_count": 21,
      "methods_only_count": 1,
      "candidate_locations": [
        "ByteBufferParser.scala:35"
      ]
    },
    "munit-bdba0b423fb14583152f7a261ec49ff2c1a399e9.tgz": {
      "files": 15,
      "lines": 786,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 4867.57,
          "dryscala": 4529.618
        },
        {
          "dryscala": 4519.504,
          "plain": 4013.372
        },
        {
          "plain": 4319.417,
          "dryscala": 5349.634
        },
        {
          "dryscala": 5535.128,
          "plain": 5301.159
        }
      ],
      "plain_median_ms": 4593.4935000000005,
      "dryscala_median_ms": 4939.626,
      "overhead_percent": 7.54,
      "findings": [],
      "v1_count": 3,
      "methods_only_count": 0,
      "candidate_locations": []
    },
    "paiges-core_2.13-0.3.0-sources.jar": {
      "files": 6,
      "lines": 1612,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 6351.996,
          "dryscala": 6531.369
        },
        {
          "dryscala": 6764.229,
          "plain": 6289.131
        },
        {
          "plain": 6232.021,
          "dryscala": 6714.846
        },
        {
          "dryscala": 6499.507,
          "plain": 6630.382
        }
      ],
      "plain_median_ms": 6320.5635,
      "dryscala_median_ms": 6623.1075,
      "overhead_percent": 4.79,
      "findings": [
        "org/typelevel/paiges/Doc.scala:138:6 [DRY201] Same typed body as org.typelevel.paiges.Doc.space (Doc.scala:116:7) after renaming. Review reuse."
      ],
      "v1_count": 2,
      "methods_only_count": 1,
      "candidate_locations": [
        "Doc.scala:138"
      ]
    },
    "pureconfig-core_3-0.17.12-sources.jar": {
      "files": 41,
      "lines": 5025,
      "cpu_affinity": [
        0,
        1,
        2
      ],
      "pairs_ms": [
        {
          "plain": 12290.628,
          "dryscala": 12007.63
        },
        {
          "dryscala": 12757.85,
          "plain": 11440.247
        },
        {
          "plain": 11713.818,
          "dryscala": 12734.506
        },
        {
          "dryscala": 12248.626,
          "plain": 11552.974
        }
      ],
      "plain_median_ms": 11633.396,
      "dryscala_median_ms": 12491.565999999999,
      "overhead_percent": 7.38,
      "findings": [],
      "v1_count": 1,
      "methods_only_count": 0,
      "candidate_locations": []
    },
    "scopt_2.13-4.0.0-sources.jar": {
      "files": 10,
      "lines": 1551,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 6591.999,
          "dryscala": 7384.463
        },
        {
          "dryscala": 7565.201,
          "plain": 7067.215
        },
        {
          "plain": 8059.11,
          "dryscala": 7406.901
        },
        {
          "dryscala": 6421.052,
          "plain": 6750.362
        }
      ],
      "plain_median_ms": 6908.788500000001,
      "dryscala_median_ms": 7395.682,
      "overhead_percent": 7.05,
      "findings": [
        "scopt/ORunner.scala:95:39 [DRY201] Same typed body as scopt.ORunner.renderUsage.usageColumn1.$anonfun (ORunner.scala:90:40) after renaming. Review reuse.",
        "scopt/ORunner.scala:100:39 [DRY201] Same typed body as scopt.ORunner.renderUsage.usageColumn1.$anonfun (ORunner.scala:90:40) after renaming. Review reuse.",
        "scopt/ORunner.scala:399:30 [DRY201] Same typed body as scopt.ORunner.runParser.$anonfun (ORunner.scala:390:34) after renaming. Review reuse.",
        "scopt/OptionParser.scala:154:6 [DRY201] Same typed body as scopt.OParserBuilder.success (OParser.scala:73:7) after renaming. Review reuse.",
        "scopt/OptionParser.scala:157:6 [DRY201] Same typed body as scopt.OParserBuilder.failure (OParser.scala:76:7) after renaming. Review reuse."
      ],
      "v1_count": 8,
      "methods_only_count": 5,
      "candidate_locations": [
        "ORunner.scala:95",
        "ORunner.scala:100",
        "ORunner.scala:399"
      ]
    },
    "tasty-core_3-3.3.7-sources.jar": {
      "files": 8,
      "lines": 1381,
      "cpu_affinity": [
        3,
        4,
        5
      ],
      "pairs_ms": [
        {
          "plain": 5804.864,
          "dryscala": 5050.34
        },
        {
          "dryscala": 5241.28,
          "plain": 5209.735
        },
        {
          "plain": 5239.854,
          "dryscala": 5084.267
        },
        {
          "dryscala": 6031.194,
          "plain": 5559.537
        }
      ],
      "plain_median_ms": 5399.6955,
      "dryscala_median_ms": 5162.773499999999,
      "overhead_percent": -4.39,
      "findings": [
        "dotty/tools/tasty/TastyBuffer.scala:10:14 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyBuffer.scala:92:28 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyBuffer.scala:99:27 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PRIVATE.",
        "dotty/tools/tasty/TastyBuffer.scala:103:25 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PRIVATE.",
        "dotty/tools/tasty/TastyBuffer.scala:104:28 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyBuffer.scala:110:32 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PROTECTED.",
        "dotty/tools/tasty/TastyBuffer.scala:112:22 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.HOLE.",
        "dotty/tools/tasty/TastyBuffer.scala:113:16 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PROTECTED.",
        "dotty/tools/tasty/TastyBuffer.scala:115:22 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PROTECTED.",
        "dotty/tools/tasty/TastyBuffer.scala:128:27 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyBuffer.scala:153:11 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyBuffer.scala:169:23 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyFormat.scala:278:39 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.CLASSconst.",
        "dotty/tools/tasty/TastyFormat.scala:278:45 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.APPLIEDtype.",
        "dotty/tools/tasty/TastyFormat.scala:278:51 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.LAMBDAtpt.",
        "dotty/tools/tasty/TastyFormat.scala:278:57 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.HASDEFAULT.",
        "dotty/tools/tasty/TastyFormat.scala:367:26 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.UNITconst.",
        "dotty/tools/tasty/TastyFormat.scala:369:25 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.MinorVersion.",
        "dotty/tools/tasty/TastyFormat.scala:372:29 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyBuffer.AddrWidth.",
        "dotty/tools/tasty/TastyFormat.scala:375:23 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.FINAL.",
        "dotty/tools/tasty/TastyFormat.scala:378:30 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.SEALED.",
        "dotty/tools/tasty/TastyFormat.scala:381:30 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.TRAIT.",
        "dotty/tools/tasty/TastyFormat.scala:383:31 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.ENUM.",
        "dotty/tools/tasty/TastyFormat.scala:385:29 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.LOCAL.",
        "dotty/tools/tasty/TastyFormat.scala:388:28 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.SYNTHETIC.",
        "dotty/tools/tasty/TastyFormat.scala:390:23 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.TYPEREFdirect.",
        "dotty/tools/tasty/TastyFormat.scala:393:29 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.TERMREFdirect.",
        "dotty/tools/tasty/TastyFormat.scala:426:12 [DRY104] Duplicate Int constant. Review reuse of dotty.tools.tasty.TastyBuffer.AddrWidth.",
        "dotty/tools/tasty/TastyFormat.scala:434:12 [DRY104] Duplicate Int constant. Review reuse of dotty.tools.tasty.TastyFormat.MinorVersion.",
        "dotty/tools/tasty/TastyFormat.scala:435:12 [DRY104] Duplicate Int constant. Review reuse of dotty.tools.tasty.TastyBuffer.AddrWidth.",
        "dotty/tools/tasty/TastyFormat.scala:459:12 [DRY104] Duplicate Int constant. Review reuse of dotty.tools.tasty.TastyFormat.MajorVersion.",
        "dotty/tools/tasty/TastyFormat.scala:815:32 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.UNITconst.",
        "dotty/tools/tasty/TastyHash.scala:14:16 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PROTECTED.",
        "dotty/tools/tasty/TastyHeaderUnpickler.scala:46:21 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.CASEaccessor.",
        "dotty/tools/tasty/TastyReader.scala:44:29 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.HOLE.",
        "dotty/tools/tasty/TastyReader.scala:50:34 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.HOLE.",
        "dotty/tools/tasty/TastyReader.scala:80:11 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyReader.scala:91:16 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PACKAGE.",
        "dotty/tools/tasty/TastyReader.scala:103:16 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.PROTECTED.",
        "dotty/tools/tasty/TastyReader.scala:103:35 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.HOLE.",
        "dotty/tools/tasty/util/Util.scala:9:41 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.UNITconst.",
        "dotty/tools/tasty/util/Util.scala:16:44 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.UNITconst.",
        "dotty/tools/tasty/util/Util.scala:23:43 [DRY101] Hardcoded Int literal. Review reuse of dotty.tools.tasty.TastyFormat.UNITconst."
      ],
      "v1_count": 43,
      "methods_only_count": 0,
      "candidate_locations": []
    }
  },
  "v1_sha256": "7e6672c264048829aa810104dd5db062713f205f41005f71c18305db832911d9"
}
```
