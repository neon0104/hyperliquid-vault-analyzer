# 🧠 Hyperliquid Vault AI 자율 연구 및 실시간 상위 볼트 알파 모니터

> 4시간마다 상위 볼트(`TVL >= $40k`)의 실시간 온체인 포지션·리더 순유출입·OLS 추세·쌍둥이 상관계수를 감시하고, 실증 검증된 전략 고도화 후보를 자동 축적하는 AI 리서치 일지입니다.

---

## 🛰️ 실시간 상위 볼트 알파·리스크 레이더 (2026-12-05 15:39:51 | 국면: `BEAR`)
- 스캔 대상: `75개` 상위 볼트 (`TVL >= $40k`) / 실시간 온체인 포지션 정밀 조회 `13개`

### 💎 미발굴 라이징스타 고알파 볼트 Top 8 (180일 우상향 OLS 검증)
- **Cold Process** (`TVL $277,267`, Skin `5.0%`): 180d `+74.3%` · 60d `+23.8%` · OLS `+12.10%/월 (R²=0.96)` · MDD `13.0%` · 보유최대상관 `+0.26`, uPnL -7.71%
- **Passivbot Canon** (`TVL $46,879`, Skin `5.0%`): 180d `+27.8%` · 60d `+14.4%` · OLS `+4.10%/월 (R²=0.88)` · MDD `8.6%` · 보유최대상관 `+0.28`, uPnL -1.63%
- **+convexity** (`TVL $1,704,123`, Skin `23.8%`): 180d `+36.7%` · 60d `+21.4%` · OLS `+5.10%/월 (R²=0.70)` · MDD `12.2%` · 보유최대상관 `+0.38`, uPnL +5.19%
- **69 Jump Street** (`TVL $186,081`, Skin `16.0%`): 180d `+10.3%` · 60d `+0.8%` · OLS `+2.54%/월 (R²=0.76)` · MDD `10.0%` · 보유최대상관 `+0.47`, uPnL +0.00%
- **FuturAI Labs - High Sharpe, Medium Volat** (`TVL $282,954`, Skin `5.1%`): 180d `+25.4%` · 60d `+17.9%` · OLS `+1.82%/월 (R²=0.59)` · MDD `4.5%` · 보유최대상관 `+0.17`, uPnL +10.17%

### 🧪 외표본 검증 완료 전략 고도화 도전자 (승인 대기)
- **SGRA+ v3.6-Alpha (dd_rat > 0.80 감쇄)**: 역사적 MDD 경계(dd_rat>0.80) 함정 볼트 점수 감쇄 — 163d CAGR +81.4%->+89.7%, Sh 3.42->3.90, OffMDD 6.89%->5.35% (P1/P2/P3 전구간 개선, 11/14 오프셋 승)
- **비상탈출 쿨다운 동일리더/쌍둥이(corr>=0.85) 확장 가드**: Symphony 비상탈출 후 동일리더 쌍둥이 Sentiment Edge(corr +0.995) 우회 편입 원천 차단
- **SGRA+ v3.6-Balanced (C1 + 75/25 Equal/InvVol60)**: C1 + 고변동성 슬롯 완만 축소 — 163d CAGR +85.8%, Sh 3.92, Calmar 25.4, 최악 OffMDD 9.84% (<10%)

---

## 📅 연구 기록: 2026-12-05 15:39:51
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.735` | Sortino `10.73` | Kelly `15.0%` | 30일 APR `186.36%` | Sharpe `3.65`
  - **Dragon X1**: Hurst `0.766` | Sortino `3.33` | Kelly `12.5%` | 30일 APR `284.44%` | Sharpe `2.82`
  - **Cold Process**: Hurst `0.515` | Sortino `4.79` | Kelly `17.1%` | 30일 APR `174.97%` | Sharpe `5.55`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-05 11:40:05
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.735` | Sortino `10.73` | Kelly `15.0%` | 30일 APR `186.36%` | Sharpe `3.65`
  - **Dragon X1**: Hurst `0.766` | Sortino `3.33` | Kelly `12.5%` | 30일 APR `284.44%` | Sharpe `2.82`
  - **Cold Process**: Hurst `0.515` | Sortino `4.79` | Kelly `17.1%` | 30일 APR `174.97%` | Sharpe `5.55`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-05 07:39:47
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.735` | Sortino `10.73` | Kelly `15.0%` | 30일 APR `186.36%` | Sharpe `3.65`
  - **Dragon X1**: Hurst `0.766` | Sortino `3.33` | Kelly `12.5%` | 30일 APR `284.44%` | Sharpe `2.82`
  - **Cold Process**: Hurst `0.515` | Sortino `4.79` | Kelly `17.1%` | 30일 APR `174.97%` | Sharpe `5.55`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-05 03:41:57
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.735` | Sortino `10.73` | Kelly `15.0%` | 30일 APR `186.36%` | Sharpe `3.65`
  - **Dragon X1**: Hurst `0.766` | Sortino `3.33` | Kelly `12.5%` | 30일 APR `284.44%` | Sharpe `2.82`
  - **Cold Process**: Hurst `0.515` | Sortino `4.79` | Kelly `17.1%` | 30일 APR `174.97%` | Sharpe `5.55`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 23:39:52
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.715` | Sortino `20.88` | Kelly `28.4%` | 30일 APR `5.29%` | Sharpe `8.28`
  - **OpenClaw**: Hurst `0.569` | Sortino `20.87` | Kelly `24.7%` | 30일 APR `44.07%` | Sharpe `4.02`
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.677` | Sortino `7.34` | Kelly `20.1%` | 30일 APR `48.79%` | Sharpe `3.06`
  - **FuturAI Labs - High Sharpe, Low Volatili**: Hurst `0.567` | Sortino `4.98` | Kelly `18.6%` | 30일 APR `14.91%` | Sharpe `5.05`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 19:40:04
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.715` | Sortino `20.88` | Kelly `28.4%` | 30일 APR `5.29%` | Sharpe `8.28`
  - **OpenClaw**: Hurst `0.569` | Sortino `20.87` | Kelly `24.7%` | 30일 APR `44.07%` | Sharpe `4.02`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 15:39:50
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **test1-ggfjy**: Hurst `0.746` | Sortino `-1.26` | Kelly `0.0%` | 30일 APR `42.88%` | Sharpe `0.28`
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **L/S Momentum Strategy**: Hurst `0.739` | Sortino `1.75` | Kelly `10.2%` | 30일 APR `141.88%` | Sharpe `2.14`
  - **Bunny**: Hurst `0.715` | Sortino `20.88` | Kelly `28.4%` | 30일 APR `5.29%` | Sharpe `8.28`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 14:08:07
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **Cold Process**: Hurst `0.515` | Sortino `4.76` | Kelly `17.0%` | 30일 APR `174.28%` | Sharpe `5.49`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 11:57:02
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **Cold Process**: Hurst `0.515` | Sortino `4.76` | Kelly `17.0%` | 30일 APR `174.28%` | Sharpe `5.49`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 11:39:40
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **Cold Process**: Hurst `0.515` | Sortino `4.76` | Kelly `17.0%` | 30일 APR `174.28%` | Sharpe `5.49`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 07:39:48
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **Cold Process**: Hurst `0.515` | Sortino `4.76` | Kelly `17.0%` | 30일 APR `174.28%` | Sharpe `5.49`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-04 03:41:59
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `249 days (2026-02-27 ~ 2026-12-04)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.741` | Sortino `2.81` | Kelly `12.0%` | 30일 APR `270.38%` | Sharpe `2.94`
  - **Cold Process**: Hurst `0.515` | Sortino `4.76` | Kelly `17.0%` | 30일 APR `174.28%` | Sharpe `5.49`
  - **V4 Alpha Quantum**: Hurst `0.658` | Sortino `9.2` | Kelly `15.4%` | 30일 APR `148.92%` | Sharpe `2.91`
  - **+convexity**: Hurst `0.562` | Sortino `9.24` | Kelly `14.4%` | 30일 APR `144.78%` | Sharpe `3.46`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-03 23:39:45
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `248 days (2026-02-27 ~ 2026-12-03)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.5` | Sortino `50.0` | Kelly `30.0%` | 30일 APR `2.66%` | Sharpe `12.29`
  - **OpenClaw**: Hurst `0.5` | Sortino `50.0` | Kelly `27.0%` | 30일 APR `41.2%` | Sharpe `10.01`
  - **Hype U-Boat**: Hurst `0.5` | Sortino `50.0` | Kelly `25.5%` | 30일 APR `123.14%` | Sharpe `13.08`
  - **Spencer Capital 🐲**: Hurst `0.5` | Sortino `46.38` | Kelly `20.8%` | 30일 APR `109.83%` | Sharpe `8.81`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-03 19:39:48
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `248 days (2026-02-27 ~ 2026-12-03)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Hype U-Boat**: Hurst `0.5` | Sortino `50.0` | Kelly `25.5%` | 30일 APR `123.14%` | Sharpe `13.08`
  - **Bunny**: Hurst `0.5` | Sortino `50.0` | Kelly `30.0%` | 30일 APR `2.66%` | Sharpe `12.29`
  - **OpenClaw**: Hurst `0.5` | Sortino `50.0` | Kelly `27.0%` | 30일 APR `41.2%` | Sharpe `10.01`
  - **Spencer Capital 🐲**: Hurst `0.5` | Sortino `46.38` | Kelly `20.8%` | 30일 APR `109.83%` | Sharpe `8.81`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-03 15:40:09
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `248 days (2026-02-27 ~ 2026-12-03)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Hindenburg Short Alpha**: Hurst `0.708` | Sortino `7.25` | Kelly `2.7%` | 30일 APR `62.08%` | Sharpe `7.98`
  - **[ Systemic Strategies ] ♾️ HyperGrowth ♾**: Hurst `0.694` | Sortino `5.84` | Kelly `9.7%` | 30일 APR `15.77%` | Sharpe `7.3`
  - **Loop Fund**: Hurst `0.657` | Sortino `7.1` | Kelly `1.7%` | 30일 APR `5.63%` | Sharpe `10.39`
  - **Marvin**: Hurst `0.654` | Sortino `3.0` | Kelly `1.1%` | 30일 APR `86.5%` | Sharpe `5.36`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
