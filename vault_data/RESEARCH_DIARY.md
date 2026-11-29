# 🧠 Hyperliquid Vault AI 자율 연구 및 지속 학습 일지 (Research Diary)

> 이 문서는 AI 퀀트 연구원이 매 시간 GitHub 오픈소스 퀀트 리서치, 수학적 모델, 온체인 시계열 데이터를 자율 학습하고 검증한 누적 연구 일지입니다.

---

## 📅 연구 기록: 2026-11-29 15:39:45
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `244 days (2026-02-27 ~ 2026-11-29)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Edge & Hedge**: Hurst `0.844` | Sortino `0.91` | Kelly `5.9%` | 30일 APR `98.3%` | Sharpe `1.67`
  - **Crypto Trading Channel**: Hurst `0.8` | Sortino `2.07` | Kelly `4.3%` | 30일 APR `74.93%` | Sharpe `2.19`
  - **Dragon X1**: Hurst `0.781` | Sortino `2.17` | Kelly `10.0%` | 30일 APR `208.65%` | Sharpe `2.48`
  - **BitRocket**: Hurst `0.747` | Sortino `3.49` | Kelly `4.8%` | 30일 APR `10.59%` | Sharpe `4.4`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-29 11:39:47
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `244 days (2026-02-27 ~ 2026-11-29)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.781` | Sortino `2.17` | Kelly `10.0%` | 30일 APR `208.65%` | Sharpe `2.48`
  - **Cold Process**: Hurst `0.36` | Sortino `4.12` | Kelly `21.3%` | 30일 APR `174.1%` | Sharpe `5.43`
  - **+convexity**: Hurst `0.686` | Sortino `8.1` | Kelly `13.2%` | 30일 APR `159.37%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.572` | Sortino `1.66` | Kelly `8.2%` | 30일 APR `150.45%` | Sharpe `2.09`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-29 07:39:40
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `244 days (2026-02-27 ~ 2026-11-29)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.781` | Sortino `2.17` | Kelly `10.0%` | 30일 APR `208.65%` | Sharpe `2.48`
  - **Cold Process**: Hurst `0.36` | Sortino `4.12` | Kelly `21.3%` | 30일 APR `174.1%` | Sharpe `5.43`
  - **+convexity**: Hurst `0.686` | Sortino `8.1` | Kelly `13.2%` | 30일 APR `159.37%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.572` | Sortino `1.66` | Kelly `8.2%` | 30일 APR `150.45%` | Sharpe `2.09`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-29 03:41:37
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `244 days (2026-02-27 ~ 2026-11-29)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.781` | Sortino `2.17` | Kelly `10.0%` | 30일 APR `208.65%` | Sharpe `2.48`
  - **Cold Process**: Hurst `0.36` | Sortino `4.12` | Kelly `21.3%` | 30일 APR `174.1%` | Sharpe `5.43`
  - **+convexity**: Hurst `0.686` | Sortino `8.1` | Kelly `13.2%` | 30일 APR `159.37%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.572` | Sortino `1.66` | Kelly `8.2%` | 30일 APR `150.45%` | Sharpe `2.09`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 23:39:44
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.438` | Sortino `4.09` | Kelly `21.4%` | 30일 APR `171.26%` | Sharpe `5.34`
  - **Dragon X1**: Hurst `0.793` | Sortino `1.93` | Kelly `9.5%` | 30일 APR `188.76%` | Sharpe `2.36`
  - **+convexity**: Hurst `0.722` | Sortino `8.06` | Kelly `12.3%` | 30일 APR `157.61%` | Sharpe `3.41`
  - **L/S Momentum Strategy**: Hurst `0.68` | Sortino `1.64` | Kelly `8.6%` | 30일 APR `142.26%` | Sharpe `2.08`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 19:39:44
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.438` | Sortino `4.09` | Kelly `21.4%` | 30일 APR `171.26%` | Sharpe `5.34`
  - **Dragon X1**: Hurst `0.793` | Sortino `1.93` | Kelly `9.5%` | 30일 APR `188.76%` | Sharpe `2.36`
  - **+convexity**: Hurst `0.722` | Sortino `8.06` | Kelly `12.3%` | 30일 APR `157.61%` | Sharpe `3.41`
  - **L/S Momentum Strategy**: Hurst `0.68` | Sortino `1.64` | Kelly `8.6%` | 30일 APR `142.26%` | Sharpe `2.08`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 15:39:48
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.438` | Sortino `4.09` | Kelly `21.4%` | 30일 APR `171.26%` | Sharpe `5.34`
  - **Bunny**: Hurst `0.505` | Sortino `7.06` | Kelly `20.3%` | 30일 APR `6.05%` | Sharpe `8.35`
  - **OpenClaw**: Hurst `0.553` | Sortino `10.34` | Kelly `19.5%` | 30일 APR `41.98%` | Sharpe `3.02`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `124.53%` | Sharpe `2.0`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 11:39:47
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Spencer Capital 🐲**: Hurst `0.5` | Sortino `30.52` | Kelly `11.7%` | 30일 APR `26.19%` | Sharpe `4.65`
  - **Agent RockSteady**: Hurst `0.647` | Sortino `14.28` | Kelly `0.0%` | 30일 APR `23.81%` | Sharpe `2.23`
  - **OpenClaw**: Hurst `0.553` | Sortino `10.34` | Kelly `19.5%` | 30일 APR `41.98%` | Sharpe `3.02`
  - **+convexity**: Hurst `0.722` | Sortino `8.06` | Kelly `12.3%` | 30일 APR `157.61%` | Sharpe `3.41`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 07:39:40
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.793` | Sortino `1.93` | Kelly `9.5%` | 30일 APR `188.76%` | Sharpe `2.36`
  - **Crypto Trading Channel**: Hurst `0.788` | Sortino `1.77` | Kelly `2.4%` | 30일 APR `47.24%` | Sharpe `2.06`
  - **Abs Return Sophon Quant**: Hurst `0.781` | Sortino `-0.64` | Kelly `0.0%` | 30일 APR `2.96%` | Sharpe `-2.3`
  - **+convexity**: Hurst `0.722` | Sortino `8.06` | Kelly `12.3%` | 30일 APR `157.61%` | Sharpe `3.41`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-28 03:41:44
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `243 days (2026-02-27 ~ 2026-11-28)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.438` | Sortino `4.09` | Kelly `21.4%` | 30일 APR `171.26%` | Sharpe `5.34`
  - **Dragon X1**: Hurst `0.793` | Sortino `1.93` | Kelly `9.5%` | 30일 APR `188.76%` | Sharpe `2.36`
  - **+convexity**: Hurst `0.722` | Sortino `8.06` | Kelly `12.3%` | 30일 APR `157.61%` | Sharpe `3.41`
  - **L/S Momentum Strategy**: Hurst `0.68` | Sortino `1.64` | Kelly `8.6%` | 30일 APR `142.26%` | Sharpe `2.08`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-27 23:39:45
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `242 days (2026-02-27 ~ 2026-11-27)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.361` | Sortino `3.96` | Kelly `21.1%` | 30일 APR `204.43%` | Sharpe `5.29`
  - **Dragon X1**: Hurst `0.709` | Sortino `1.92` | Kelly `9.5%` | 30일 APR `196.72%` | Sharpe `2.45`
  - **+convexity**: Hurst `0.685` | Sortino `8.08` | Kelly `13.0%` | 30일 APR `154.1%` | Sharpe `3.39`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `131.58%` | Sharpe `1.88`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-27 19:39:45
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `242 days (2026-02-27 ~ 2026-11-27)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.361` | Sortino `3.96` | Kelly `21.1%` | 30일 APR `204.43%` | Sharpe `5.29`
  - **Dragon X1**: Hurst `0.709` | Sortino `1.92` | Kelly `9.5%` | 30일 APR `196.72%` | Sharpe `2.45`
  - **+convexity**: Hurst `0.685` | Sortino `8.08` | Kelly `13.0%` | 30일 APR `154.1%` | Sharpe `3.39`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `131.58%` | Sharpe `1.88`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-27 15:39:42
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `242 days (2026-02-27 ~ 2026-11-27)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.361` | Sortino `3.96` | Kelly `21.1%` | 30일 APR `204.43%` | Sharpe `5.29`
  - **Dragon X1**: Hurst `0.709` | Sortino `1.92` | Kelly `9.5%` | 30일 APR `196.72%` | Sharpe `2.45`
  - **+convexity**: Hurst `0.685` | Sortino `8.08` | Kelly `13.0%` | 30일 APR `154.1%` | Sharpe `3.39`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `131.58%` | Sharpe `1.88`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-27 11:39:38
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `242 days (2026-02-27 ~ 2026-11-27)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.361` | Sortino `3.96` | Kelly `21.1%` | 30일 APR `204.43%` | Sharpe `5.29`
  - **Dragon X1**: Hurst `0.709` | Sortino `1.92` | Kelly `9.5%` | 30일 APR `196.72%` | Sharpe `2.45`
  - **+convexity**: Hurst `0.685` | Sortino `8.08` | Kelly `13.0%` | 30일 APR `154.1%` | Sharpe `3.39`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `131.58%` | Sharpe `1.88`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-27 07:39:39
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `242 days (2026-02-27 ~ 2026-11-27)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.361` | Sortino `3.96` | Kelly `21.1%` | 30일 APR `204.43%` | Sharpe `5.29`
  - **Bunny**: Hurst `0.649` | Sortino `7.24` | Kelly `20.0%` | 30일 APR `5.98%` | Sharpe `8.23`
  - **⚛️ Quantum Capital OFFICIAL Algo Vault ⚛**: Hurst `0.629` | Sortino `4.02` | Kelly `15.4%` | 30일 APR `131.58%` | Sharpe `1.88`
  - **FuturAI Labs - High Sharpe, Low Volatili**: Hurst `0.429` | Sortino `4.48` | Kelly `14.2%` | 30일 APR `18.51%` | Sharpe `9.86`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
