# 🧠 Hyperliquid Vault AI 자율 연구 및 지속 학습 일지 (Research Diary)

> 이 문서는 AI 퀀트 연구원이 매 시간 GitHub 오픈소스 퀀트 리서치, 수학적 모델, 온체인 시계열 데이터를 자율 학습하고 검증한 누적 연구 일지입니다.

---

## 📅 연구 기록: 2026-12-24 03:42:57
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `268 days (2026-02-27 ~ 2026-12-24)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **22Cap**: Hurst `0.828` | Sortino `7.96` | Kelly `9.4%` | 30일 APR `34.29%` | Sharpe `11.03`
  - **HyperBotPro**: Hurst `0.822` | Sortino `1.66` | Kelly `0.0%` | 30일 APR `1.58%` | Sharpe `6.69`
  - **[ Systemic Strategies ] ♾️ HyperGrowth ♾**: Hurst `0.783` | Sortino `7.0` | Kelly `12.3%` | 30일 APR `202.97%` | Sharpe `7.97`
  - **reverse mid curver**: Hurst `0.755` | Sortino `-1.74` | Kelly `2.6%` | 30일 APR `10.74%` | Sharpe `-7.69`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
