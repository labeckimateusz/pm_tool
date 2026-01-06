# AI User Mode DOE Screening Report

Prompt: `is V1 good algorithm ?`
Timeout cap: 180s

## Model Screen (baseline settings)

| model | avg_s | p95_s | pass_rate | error_rate | last_error |
| --- | --- | --- | --- | --- | --- |
| qwen2.5-coder:3b-instruct | 3.160683510999661 | 3.160683510999661 | 0.0 | 0.0 |  |
| qwen2.5-coder:7b-instruct | 34.26674119800009 | 34.26674119800009 | 0.0 | 0.0 |  |

## DOE Factors
- model: qwen2.5-coder:3b-instruct, qwen2.5-coder:7b-instruct
- max_tokens: 128, 256
- context_window: 1024, 2048
- similarity_top_k: 2, 3

## DOE Results (per configuration)

| model | max_tokens | context_window | similarity_top_k | avg_s | pass_rate | error_rate | p95_s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen2.5-coder:3b-instruct | 128 | 1024 | 3 | 15.590562527002476 | 1.0 | 0.0 | 15.595537439000328 |
| qwen2.5-coder:7b-instruct | 128 | 1024 | 3 | 33.86378755699843 | 1.0 | 0.0 | 34.57899464029761 |
| qwen2.5-coder:3b-instruct | 256 | 2048 | 2 | 7.651731571502751 | 0.5 | 0.0 | 11.489583175951703 |
| qwen2.5-coder:7b-instruct | 128 | 2048 | 2 | 0.9189653589965019 | 0.0 | 0.0 | 1.2479726610949 |
| qwen2.5-coder:3b-instruct | 256 | 1024 | 2 | 6.9108987740000885 | 0.0 | 0.0 | 10.777951160598969 |
| qwen2.5-coder:7b-instruct | 128 | 1024 | 2 | 9.683552052996674 | 0.0 | 0.0 | 17.899428913294468 |
| qwen2.5-coder:7b-instruct | 256 | 2048 | 3 | 17.482106416497118 | 0.0 | 0.0 | 32.131971040948336 |
| qwen2.5-coder:3b-instruct | 128 | 1024 | 2 | 181.0 | 0.0 | 1.0 | 181.0 |
| qwen2.5-coder:3b-instruct | 128 | 2048 | 2 | 181.0 | 0.0 | 1.0 | 181.0 |
| qwen2.5-coder:3b-instruct | 128 | 2048 | 3 | 181.0 | 0.0 | 1.0 | 181.0 |
| qwen2.5-coder:3b-instruct | 256 | 1024 | 3 | 181.0 | 0.0 | 1.0 | 181.0 |
| qwen2.5-coder:3b-instruct | 256 | 2048 | 3 | 181.0 | 0.0 | 1.0 | 181.0 |
| qwen2.5-coder:7b-instruct | 128 | 2048 | 3 | 601.0 | 0.0 | 1.0 | 601.0 |
| qwen2.5-coder:7b-instruct | 256 | 1024 | 2 | 601.0 | 0.0 | 1.0 | 601.0 |
| qwen2.5-coder:7b-instruct | 256 | 1024 | 3 | 601.0 | 0.0 | 1.0 | 601.0 |
| qwen2.5-coder:7b-instruct | 256 | 2048 | 2 | 601.0 | 0.0 | 1.0 | 601.0 |

## Best Configuration
- model: qwen2.5-coder:3b-instruct
- max_tokens: 128
- context_window: 1024
- similarity_top_k: 3
- avg latency: 15.59s
- p95 latency: 15.60s
- pass rate: 100%

## Sample Answer (Best Model Screen)
```
Based on the provided context, there is no specific mention of an algorithm named "V1" or any comparison to determine if it is a good algorithm. The text focuses on various routing constraints, conversion methods, and optimization workflows but does not discuss the performance or effectiveness of any particular algorithm by name.
```

## Sample Answer (Best Configuration)
```
Based on the provided context, there is no specific information about an algorithm named "V1" being discussed or evaluated. The text focuses on various aspects of logistics optimization, including data preprocessing, conversion, distance matrix calculation, policy selection, and optimization algorithms like M. Dombek for FAZA 1 and VRP/TSP for FAZA 2. Without additional details about the specific algorithm "V1," it is not possible to determine if it is good or not.
```

