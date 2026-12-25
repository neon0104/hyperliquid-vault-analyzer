# 🧠 Hyperliquid Vault AI 자율 연구 및 지속 학습 일지 (Research Diary)

> 이 문서는 AI 퀀트 연구원이 매 시간 GitHub 오픈소스 퀀트 리서치, 수학적 모델, 온체인 시계열 데이터를 자율 학습하고 검증한 누적 연구 일지입니다.

---

## 📅 연구 기록: 2026-12-25 19:39:34
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `267 days (2026-02-27 ~ 2026-12-23)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `17.21%` | Sharpe `-2.27`
  - **Marvin**: Hurst `0.836` | Sortino `3.79` | Kelly `5.5%` | 30일 APR `7.83%` | Sharpe `2.88`
  - **L/S Momentum Strategy**: Hurst `0.755` | Sortino `1.63` | Kelly `7.3%` | 30일 APR `4.29%` | Sharpe `2.12`
  - **Passivbot Canon**: Hurst `0.751` | Sortino `9.79` | Kelly `19.1%` | 30일 APR `91.15%` | Sharpe `6.78`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
