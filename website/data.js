window.GTB = {
 "rows": [
  {
   "name": "Claude Opus 5.5",
   "agent": "tellushive",
   "condition": "TellusHive agent + calculation tools (Claude Code)",
   "max_tokens": "CLI",
   "kind": "score",
   "n": 338,
   "correct": 338,
   "pct": 100.0,
   "ci95": [
    98.9,
    100.0
   ],
   "by_method": {
    "pile_axial": [
     62,
     62
    ],
    "pile_group": [
     36,
     36
    ],
    "retaining_wall": [
     77,
     77
    ],
    "seepage": [
     41,
     41
    ],
    "shallow_bearing": [
     42,
     42
    ],
    "shallow_settlement": [
     37,
     37
    ],
    "slope_stability": [
     43,
     43
    ]
   },
   "notes": "Single TellusHive agent; Claude Code runs as the model with TellusHive tools over MCP (calc_sheet, run_python, design modules, standards search). 81 reworded problems rerun on 0.4.1; 257 unchanged problems keep the release 0.4 answers re-graded with the 0.4.1 keys.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "GPT-6.2-sol",
   "agent": "tellushive",
   "condition": "TellusHive agent + calculation tools (Codex)",
   "max_tokens": "CLI",
   "kind": "score",
   "n": 338,
   "correct": 335,
   "pct": 99.1,
   "ci95": [
    97.4,
    99.7
   ],
   "by_method": {
    "pile_axial": [
     59,
     62
    ],
    "pile_group": [
     36,
     36
    ],
    "retaining_wall": [
     77,
     77
    ],
    "seepage": [
     41,
     41
    ],
    "shallow_bearing": [
     42,
     42
    ],
    "shallow_settlement": [
     37,
     37
    ],
    "slope_stability": [
     43,
     43
    ]
   },
   "notes": "Single TellusHive agent; Codex CLI with TellusHive tools over MCP.",
   "source": "paper",
   "vs": {
    "gained": 11,
    "lost": 0,
    "p": 0.000977
   }
  },
  {
   "name": "GPT-6.1-terra",
   "agent": "tellushive",
   "condition": "TellusHive agent + calculation tools (Codex)",
   "max_tokens": "CLI",
   "kind": "score",
   "n": 338,
   "correct": 324,
   "pct": 95.9,
   "ci95": [
    93.2,
    97.5
   ],
   "by_method": {
    "pile_axial": [
     54,
     62
    ],
    "pile_group": [
     36,
     36
    ],
    "retaining_wall": [
     75,
     77
    ],
    "seepage": [
     37,
     41
    ],
    "shallow_bearing": [
     42,
     42
    ],
    "shallow_settlement": [
     37,
     37
    ],
    "slope_stability": [
     43,
     43
    ]
   },
   "notes": "Single TellusHive agent; Codex CLI (reasoning effort medium) with TellusHive tools over MCP.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Qwen4-35B-A3B (NVFP4)",
   "agent": "python",
   "condition": "--agent python, thinking, T 1.0, one sample",
   "max_tokens": "250,000",
   "kind": "score",
   "n": 338,
   "correct": 296,
   "pct": 87.6,
   "ci95": [
    83.6,
    90.7
   ],
   "by_method": {
    "pile_axial": [
     51,
     62
    ],
    "pile_group": [
     25,
     36
    ],
    "retaining_wall": [
     71,
     77
    ],
    "seepage": [
     35,
     41
    ],
    "shallow_bearing": [
     40,
     42
    ],
    "shallow_settlement": [
     35,
     37
    ],
    "slope_stability": [
     39,
     43
    ]
   },
   "source": "community",
   "contributor": "nextgenerationlabs",
   "issue": "https://github.com/Sompote/geotechbenchr/issues/1",
   "notes": "Harness python agent (different protocol from direct and vote rows), NVFP4 weights. 15 of 338 problems ran with a 32,000-token cap; two failed problems were re-run with the caps lifted and the passing attempt kept (up to +2 problems). run_python was not sandboxed and the code was not logged. No per-item file submitted."
  },
  {
   "name": "DeepSeek-V4.1-Flash",
   "agent": "direct",
   "condition": "direct, API, default reasoning, 32,000 tok",
   "max_tokens": "32,000",
   "kind": "score",
   "n": 338,
   "correct": 280,
   "pct": 82.8,
   "ci95": [
    78.5,
    86.5
   ],
   "by_method": {
    "pile_axial": [
     52,
     62
    ],
    "pile_group": [
     30,
     36
    ],
    "retaining_wall": [
     60,
     77
    ],
    "seepage": [
     38,
     41
    ],
    "shallow_bearing": [
     41,
     42
    ],
    "shallow_settlement": [
     24,
     37
    ],
    "slope_stability": [
     35,
     43
    ]
   },
   "notes": "OpenRouter, no tools; run with this harness (gtb run).",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Qwen3.8-27B",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 245,
   "pct": 72.5,
   "ci95": [
    67.5,
    77.0
   ],
   "by_method": {
    "pile_axial": [
     48,
     62
    ],
    "pile_group": [
     27,
     36
    ],
    "retaining_wall": [
     53,
     77
    ],
    "seepage": [
     35,
     41
    ],
    "shallow_bearing": [
     29,
     42
    ],
    "shallow_settlement": [
     17,
     37
    ],
    "slope_stability": [
     36,
     43
    ]
   },
   "notes": "Self-consistency, no reference used to pick the answer. A100 80 GB, bf16.",
   "source": "paper",
   "vs": {
    "gained": 46,
    "lost": 7,
    "p": 4e-08
   }
  },
  {
   "name": "Qwen3.8-27B + GRPO",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 243,
   "pct": 71.9,
   "ci95": [
    66.9,
    76.4
   ],
   "by_method": {
    "pile_axial": [
     46,
     62
    ],
    "pile_group": [
     25,
     36
    ],
    "retaining_wall": [
     52,
     77
    ],
    "seepage": [
     37,
     41
    ],
    "shallow_bearing": [
     29,
     42
    ],
    "shallow_settlement": [
     19,
     37
    ],
    "slope_stability": [
     35,
     43
    ]
   },
   "notes": "GRPO pilot, 50 steps, tolerance reward.",
   "source": "paper",
   "vs": {
    "gained": 13,
    "lost": 15,
    "p": 0.851
   }
  },
  {
   "name": "Qwen4-35B-A3B (NVFP4)",
   "agent": "direct",
   "condition": "direct, thinking mode (reasoning effort high, T 1.0), 32,768 tok",
   "max_tokens": "32,768",
   "kind": "score",
   "n": 338,
   "correct": 213,
   "pct": 63.0,
   "ci95": [
    57.8,
    68.0
   ],
   "by_method": {
    "pile_axial": [
     37,
     62
    ],
    "pile_group": [
     18,
     36
    ],
    "retaining_wall": [
     50,
     77
    ],
    "seepage": [
     33,
     41
    ],
    "shallow_bearing": [
     36,
     42
    ],
    "shallow_settlement": [
     13,
     37
    ],
    "slope_stability": [
     26,
     43
    ]
   },
   "notes": "Thinking on, top-p 0.95, top-k 20, one sample. vLLM 0.36 nightly on one RTX 5090 (Vast), weights TechPrototyper/Qwen4-35B-A3B-NVFP4-W4A16-vllm, NVFP4 KV cache. 84 of 338 replies hit the 32,768-token cap before the answer block and score zero; 83.9 % of the answered problems are right.",
   "source": "maintainer",
   "vs": {
    "gained": 78,
    "lost": 28,
    "p": 1.25e-06
   }
  },
  {
   "name": "Qwen3.8-27B",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 206,
   "pct": 60.9,
   "ci95": [
    55.7,
    66.0
   ],
   "by_method": {
    "pile_axial": [
     42,
     62
    ],
    "pile_group": [
     24,
     36
    ],
    "retaining_wall": [
     46,
     77
    ],
    "seepage": [
     30,
     41
    ],
    "shallow_bearing": [
     25,
     42
    ],
    "shallow_settlement": [
     11,
     37
    ],
    "slope_stability": [
     28,
     43
    ]
   },
   "notes": "No fine-tuning. A100 80 GB, bf16.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Qwen3.8-27B + GRPO",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 199,
   "pct": 58.9,
   "ci95": [
    53.6,
    64.0
   ],
   "by_method": {
    "pile_axial": [
     43,
     62
    ],
    "pile_group": [
     26,
     36
    ],
    "retaining_wall": [
     44,
     77
    ],
    "seepage": [
     26,
     41
    ],
    "shallow_bearing": [
     19,
     42
    ],
    "shallow_settlement": [
     11,
     37
    ],
    "slope_stability": [
     30,
     43
    ]
   },
   "notes": "GRPO pilot, 50 steps, tolerance reward.",
   "source": "paper",
   "vs": {
    "gained": 18,
    "lost": 25,
    "p": 0.36
   }
  },
  {
   "name": "Qwen4-35B-A3B (NVFP4)",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 199,
   "pct": 58.9,
   "ci95": [
    53.6,
    64.0
   ],
   "by_method": {
    "pile_axial": [
     35,
     62
    ],
    "pile_group": [
     20,
     36
    ],
    "retaining_wall": [
     48,
     77
    ],
    "seepage": [
     21,
     41
    ],
    "shallow_bearing": [
     32,
     42
    ],
    "shallow_settlement": [
     13,
     37
    ],
    "slope_stability": [
     30,
     43
    ]
   },
   "notes": "Self-consistency, no reference used to pick the answer; thinking off, T 0.6. vLLM 0.36 nightly on one RTX 5090 (Vast), weights TechPrototyper/Qwen4-35B-A3B-NVFP4-W4A16-vllm, NVFP4 KV cache.",
   "source": "maintainer",
   "vs": {
    "gained": 57,
    "lost": 21,
    "p": 5.57e-05
   }
  },
  {
   "name": "Qwen3.8-27B + RFT",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 195,
   "pct": 57.7,
   "ci95": [
    52.4,
    62.8
   ],
   "by_method": {
    "pile_axial": [
     43,
     62
    ],
    "pile_group": [
     19,
     36
    ],
    "retaining_wall": [
     43,
     77
    ],
    "seepage": [
     27,
     41
    ],
    "shallow_bearing": [
     26,
     42
    ],
    "shallow_settlement": [
     9,
     37
    ],
    "slope_stability": [
     28,
     43
    ]
   },
   "notes": "QLoRA on the model's own correct train-split solutions (rejection-sampling fine-tuning).",
   "source": "paper",
   "vs": {
    "gained": 22,
    "lost": 33,
    "p": 0.177
   }
  },
  {
   "name": "Qwen3.5-9B + GRPO",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 188,
   "pct": 55.6,
   "ci95": [
    50.3,
    60.8
   ],
   "by_method": {
    "pile_axial": [
     36,
     62
    ],
    "pile_group": [
     25,
     36
    ],
    "retaining_wall": [
     36,
     77
    ],
    "seepage": [
     27,
     41
    ],
    "shallow_bearing": [
     27,
     42
    ],
    "shallow_settlement": [
     11,
     37
    ],
    "slope_stability": [
     26,
     43
    ]
   },
   "notes": "GRPO pilot, 50 steps, tolerance reward.",
   "source": "paper",
   "vs": {
    "gained": 26,
    "lost": 24,
    "p": 0.888
   }
  },
  {
   "name": "Qwen3.5-9B",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 186,
   "pct": 55.0,
   "ci95": [
    49.7,
    60.2
   ],
   "by_method": {
    "pile_axial": [
     37,
     62
    ],
    "pile_group": [
     23,
     36
    ],
    "retaining_wall": [
     36,
     77
    ],
    "seepage": [
     30,
     41
    ],
    "shallow_bearing": [
     29,
     42
    ],
    "shallow_settlement": [
     7,
     37
    ],
    "slope_stability": [
     24,
     43
    ]
   },
   "notes": "Self-consistency, no reference used to pick the answer. RTX 5090.",
   "source": "paper",
   "vs": {
    "gained": 44,
    "lost": 8,
    "p": 4.04e-07
   }
  },
  {
   "name": "Qwen4-35B-A3B (NVFP4)",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 163,
   "pct": 48.2,
   "ci95": [
    42.9,
    53.5
   ],
   "by_method": {
    "pile_axial": [
     30,
     62
    ],
    "pile_group": [
     17,
     36
    ],
    "retaining_wall": [
     34,
     77
    ],
    "seepage": [
     18,
     41
    ],
    "shallow_bearing": [
     27,
     42
    ],
    "shallow_settlement": [
     6,
     37
    ],
    "slope_stability": [
     31,
     43
    ]
   },
   "notes": "Thinking off. vLLM 0.36 nightly on one RTX 5090 (Vast), weights TechPrototyper/Qwen4-35B-A3B-NVFP4-W4A16-vllm, NVFP4 KV cache. A check with the official BF16 weights gave 162/338 against 163/338 (38 and 39 discordant problems, McNemar p = 1), so the 4-bit weights do not change the score.",
   "source": "maintainer",
   "vs": null
  },
  {
   "name": "Qwen3.5-9B",
   "agent": "direct",
   "condition": "direct, thinking mode (first sample, T 0.6), 14,336 tok",
   "max_tokens": "14,336",
   "kind": "score",
   "n": 338,
   "correct": 159,
   "pct": 47.0,
   "ci95": [
    41.8,
    52.4
   ],
   "by_method": {
    "pile_axial": [
     35,
     62
    ],
    "pile_group": [
     21,
     36
    ],
    "retaining_wall": [
     36,
     77
    ],
    "seepage": [
     20,
     41
    ],
    "shallow_bearing": [
     23,
     42
    ],
    "shallow_settlement": [
     7,
     37
    ],
    "slope_stability": [
     17,
     43
    ]
   },
   "notes": "Thinking mode on.",
   "source": "paper",
   "vs": {
    "gained": 41,
    "lost": 32,
    "p": 0.349
   }
  },
  {
   "name": "Qwen3.5-9B + distillation",
   "agent": "vote",
   "condition": "majority vote of 8 samples, thinking mode, 14,336 tok",
   "max_tokens": "14,336",
   "kind": "score",
   "n": 338,
   "correct": 159,
   "pct": 47.0,
   "ci95": [
    41.8,
    52.4
   ],
   "by_method": {
    "pile_axial": [
     35,
     62
    ],
    "pile_group": [
     20,
     36
    ],
    "retaining_wall": [
     37,
     77
    ],
    "seepage": [
     19,
     41
    ],
    "shallow_bearing": [
     25,
     42
    ],
    "shallow_settlement": [
     4,
     37
    ],
    "slope_stability": [
     19,
     43
    ]
   },
   "notes": "QLoRA on DeepSeek-V4.1-Flash reasoning traces (668 examples); thinking mode.",
   "source": "paper",
   "vs": {
    "gained": 23,
    "lost": 50,
    "p": 0.00212
   }
  },
  {
   "name": "Qwen3.5-9B",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 150,
   "pct": 44.4,
   "ci95": [
    39.2,
    49.7
   ],
   "by_method": {
    "pile_axial": [
     29,
     62
    ],
    "pile_group": [
     19,
     36
    ],
    "retaining_wall": [
     30,
     77
    ],
    "seepage": [
     23,
     41
    ],
    "shallow_bearing": [
     24,
     42
    ],
    "shallow_settlement": [
     4,
     37
    ],
    "slope_stability": [
     21,
     43
    ]
   },
   "notes": "Reference row for the 9B fine-tuning comparisons.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Gemma-4-12B-it",
   "agent": "vote",
   "condition": "majority vote of 8 samples, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 146,
   "pct": 43.2,
   "ci95": [
    38.0,
    48.5
   ],
   "by_method": {
    "pile_axial": [
     32,
     62
    ],
    "pile_group": [
     15,
     36
    ],
    "retaining_wall": [
     27,
     77
    ],
    "seepage": [
     16,
     41
    ],
    "shallow_bearing": [
     29,
     42
    ],
    "shallow_settlement": [
     4,
     37
    ],
    "slope_stability": [
     23,
     43
    ]
   },
   "notes": "FP8 weights, text only, RTX 5090.",
   "source": "paper",
   "vs": {
    "gained": 43,
    "lost": 14,
    "p": 0.000154
   }
  },
  {
   "name": "Qwen3.5-9B + GRPO",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 146,
   "pct": 43.2,
   "ci95": [
    38.0,
    48.5
   ],
   "by_method": {
    "pile_axial": [
     31,
     62
    ],
    "pile_group": [
     19,
     36
    ],
    "retaining_wall": [
     31,
     77
    ],
    "seepage": [
     18,
     41
    ],
    "shallow_bearing": [
     22,
     42
    ],
    "shallow_settlement": [
     3,
     37
    ],
    "slope_stability": [
     22,
     43
    ]
   },
   "notes": "GRPO pilot, 50 steps, tolerance reward.",
   "source": "paper",
   "vs": {
    "gained": 28,
    "lost": 32,
    "p": 0.699
   }
  },
  {
   "name": "Qwen3.5-9B + RFT",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 143,
   "pct": 42.3,
   "ci95": [
    37.2,
    47.6
   ],
   "by_method": {
    "pile_axial": [
     30,
     62
    ],
    "pile_group": [
     18,
     36
    ],
    "retaining_wall": [
     24,
     77
    ],
    "seepage": [
     20,
     41
    ],
    "shallow_bearing": [
     23,
     42
    ],
    "shallow_settlement": [
     6,
     37
    ],
    "slope_stability": [
     22,
     43
    ]
   },
   "notes": "QLoRA on the model's own correct train-split solutions (rejection-sampling fine-tuning).",
   "source": "paper",
   "vs": {
    "gained": 35,
    "lost": 42,
    "p": 0.494
   }
  },
  {
   "name": "Qwen3.5-9B",
   "agent": "direct",
   "condition": "direct, greedy, 6,144 tok",
   "max_tokens": "6,144",
   "kind": "score",
   "n": 338,
   "correct": 141,
   "pct": 41.7,
   "ci95": [
    36.6,
    47.0
   ],
   "by_method": {
    "pile_axial": [
     28,
     62
    ],
    "pile_group": [
     18,
     36
    ],
    "retaining_wall": [
     26,
     77
    ],
    "seepage": [
     21,
     41
    ],
    "shallow_bearing": [
     20,
     42
    ],
    "shallow_settlement": [
     7,
     37
    ],
    "slope_stability": [
     21,
     43
    ]
   },
   "notes": "Shorter output budget; reference row for the 9B SFT row.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Gemma-4-12B-it",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 117,
   "pct": 34.6,
   "ci95": [
    29.7,
    39.8
   ],
   "by_method": {
    "pile_axial": [
     28,
     62
    ],
    "pile_group": [
     12,
     36
    ],
    "retaining_wall": [
     22,
     77
    ],
    "seepage": [
     11,
     41
    ],
    "shallow_bearing": [
     19,
     42
    ],
    "shallow_settlement": [
     4,
     37
    ],
    "slope_stability": [
     21,
     43
    ]
   },
   "notes": "FP8 weights, text only, RTX 5090.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Qwen3.5-9B + distillation",
   "agent": "direct",
   "condition": "direct, thinking mode (first sample, T 0.6), 14,336 tok",
   "max_tokens": "14,336",
   "kind": "score",
   "n": 338,
   "correct": 93,
   "pct": 27.5,
   "ci95": [
    23.0,
    32.5
   ],
   "by_method": {
    "pile_axial": [
     26,
     62
    ],
    "pile_group": [
     13,
     36
    ],
    "retaining_wall": [
     14,
     77
    ],
    "seepage": [
     13,
     41
    ],
    "shallow_bearing": [
     14,
     42
    ],
    "shallow_settlement": [
     2,
     37
    ],
    "slope_stability": [
     11,
     43
    ]
   },
   "notes": "QLoRA on DeepSeek-V4.1-Flash reasoning traces; 68 % of samples reach the token limit.",
   "source": "paper",
   "vs": {
    "gained": 15,
    "lost": 81,
    "p": 4.03e-12
   }
  },
  {
   "name": "Qwen3.8-27B + SFT",
   "agent": "direct",
   "condition": "direct, greedy, 8,192 tok",
   "max_tokens": "8,192",
   "kind": "score",
   "n": 338,
   "correct": 70,
   "pct": 20.7,
   "ci95": [
    16.7,
    25.3
   ],
   "by_method": {
    "pile_axial": [
     15,
     62
    ],
    "pile_group": [
     11,
     36
    ],
    "retaining_wall": [
     10,
     77
    ],
    "seepage": [
     11,
     41
    ],
    "shallow_bearing": [
     12,
     42
    ],
    "shallow_settlement": [
     1,
     37
    ],
    "slope_stability": [
     10,
     43
    ]
   },
   "notes": "QLoRA on verified Claude Opus 5.5 solutions (answer-first summaries).",
   "source": "paper",
   "vs": {
    "gained": 8,
    "lost": 144,
    "p": 2.17e-33
   }
  },
  {
   "name": "Qwen3.5-9B + SFT",
   "agent": "direct",
   "condition": "direct, greedy, 6,144 tok",
   "max_tokens": "6,144",
   "kind": "score",
   "n": 338,
   "correct": 42,
   "pct": 12.4,
   "ci95": [
    9.3,
    16.4
   ],
   "by_method": {
    "pile_axial": [
     10,
     62
    ],
    "pile_group": [
     7,
     36
    ],
    "retaining_wall": [
     2,
     77
    ],
    "seepage": [
     8,
     41
    ],
    "shallow_bearing": [
     7,
     42
    ],
    "shallow_settlement": [
     1,
     37
    ],
    "slope_stability": [
     7,
     43
    ]
   },
   "notes": "QLoRA on 1,155 verified Claude Opus 5.5 solutions (answer-first summaries).",
   "source": "paper",
   "vs": {
    "gained": 5,
    "lost": 104,
    "p": 3.78e-25
   }
  },
  {
   "name": "Qwen3.8-27B",
   "agent": "vote",
   "condition": "pass@8 (any of 8 samples right), 8,192 tok",
   "max_tokens": "8,192",
   "kind": "oracle",
   "n": 338,
   "correct": 273,
   "pct": 80.8,
   "ci95": [
    76.2,
    84.6
   ],
   "by_method": {
    "pile_axial": [
     52,
     62
    ],
    "pile_group": [
     27,
     36
    ],
    "retaining_wall": [
     59,
     77
    ],
    "seepage": [
     41,
     41
    ],
    "shallow_bearing": [
     36,
     42
    ],
    "shallow_settlement": [
     21,
     37
    ],
    "slope_stability": [
     37,
     43
    ]
   },
   "notes": "Upper bound, not a deployable score.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Qwen4-35B-A3B (NVFP4)",
   "agent": "vote",
   "condition": "pass@8 (any of 8 samples right), 8,192 tok",
   "max_tokens": "8,192",
   "kind": "oracle",
   "n": 338,
   "correct": 255,
   "pct": 75.4,
   "ci95": [
    70.6,
    79.7
   ],
   "by_method": {
    "pile_axial": [
     42,
     62
    ],
    "pile_group": [
     26,
     36
    ],
    "retaining_wall": [
     58,
     77
    ],
    "seepage": [
     32,
     41
    ],
    "shallow_bearing": [
     38,
     42
    ],
    "shallow_settlement": [
     20,
     37
    ],
    "slope_stability": [
     39,
     43
    ]
   },
   "notes": "Upper bound, not a deployable score.",
   "source": "maintainer",
   "vs": null
  },
  {
   "name": "Qwen3.5-9B",
   "agent": "vote",
   "condition": "pass@8 (any of 8 samples right), 8,192 tok",
   "max_tokens": "8,192",
   "kind": "oracle",
   "n": 338,
   "correct": 221,
   "pct": 65.4,
   "ci95": [
    60.2,
    70.3
   ],
   "by_method": {
    "pile_axial": [
     38,
     62
    ],
    "pile_group": [
     26,
     36
    ],
    "retaining_wall": [
     47,
     77
    ],
    "seepage": [
     31,
     41
    ],
    "shallow_bearing": [
     37,
     42
    ],
    "shallow_settlement": [
     14,
     37
    ],
    "slope_stability": [
     28,
     43
    ]
   },
   "notes": "Upper bound, not a deployable score.",
   "source": "paper",
   "vs": null
  },
  {
   "name": "Gemma-4-12B-it",
   "agent": "vote",
   "condition": "pass@8 (any of 8 samples right), 8,192 tok",
   "max_tokens": "8,192",
   "kind": "oracle",
   "n": 338,
   "correct": 198,
   "pct": 58.6,
   "ci95": [
    53.3,
    63.7
   ],
   "by_method": {
    "pile_axial": [
     39,
     62
    ],
    "pile_group": [
     23,
     36
    ],
    "retaining_wall": [
     38,
     77
    ],
    "seepage": [
     30,
     41
    ],
    "shallow_bearing": [
     33,
     42
    ],
    "shallow_settlement": [
     8,
     37
    ],
    "slope_stability": [
     27,
     43
    ]
   },
   "notes": "Upper bound, not a deployable score.",
   "source": "paper",
   "vs": null
  }
 ],
 "methods": [
  "pile_axial",
  "pile_group",
  "retaining_wall",
  "seepage",
  "shallow_bearing",
  "shallow_settlement",
  "slope_stability"
 ],
 "holdout_by_method": {
  "pile_axial": 62,
  "pile_group": 36,
  "retaining_wall": 77,
  "seepage": 41,
  "shallow_bearing": 42,
  "shallow_settlement": 37,
  "slope_stability": 43
 },
 "n_items": 1018,
 "n_quantities": 2227,
 "n_holdout": 338,
 "n_train": 680
};
