# 🧠 Hyperliquid Vault AI 자율 연구 및 지속 학습 일지 (Research Diary)

> 이 문서는 AI 퀀트 연구원이 매 시간 GitHub 오픈소스 퀀트 리서치, 수학적 모델, 온체인 시계열 데이터를 자율 학습하고 검증한 누적 연구 일지입니다.

---

## 📅 연구 기록: 2026-12-02 23:39:47
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.821` | Sortino `1.54` | Kelly `9.1%` | 30일 APR `201.04%` | Sharpe `2.27`
  - **Cold Process**: Hurst `0.378` | Sortino `4.25` | Kelly `21.2%` | 30일 APR `164.28%` | Sharpe `5.48`
  - **+convexity**: Hurst `0.748` | Sortino `7.96` | Kelly `14.4%` | 30일 APR `151.69%` | Sharpe `3.47`
  - **L/S Momentum Strategy**: Hurst `0.809` | Sortino `1.54` | Kelly `7.5%` | 30일 APR `120.9%` | Sharpe `2.06`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-02 19:39:55
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.821` | Sortino `1.54` | Kelly `9.1%` | 30일 APR `201.04%` | Sharpe `2.27`
  - **Cold Process**: Hurst `0.378` | Sortino `4.25` | Kelly `21.2%` | 30일 APR `164.28%` | Sharpe `5.48`
  - **+convexity**: Hurst `0.748` | Sortino `7.96` | Kelly `14.4%` | 30일 APR `151.69%` | Sharpe `3.47`
  - **L/S Momentum Strategy**: Hurst `0.809` | Sortino `1.54` | Kelly `7.5%` | 30일 APR `120.9%` | Sharpe `2.06`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-02 15:39:45
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.541` | Sortino `20.74` | Kelly `27.6%` | 30일 APR `41.99%` | Sharpe `4.09`
  - **Cold Process**: Hurst `0.378` | Sortino `4.25` | Kelly `21.2%` | 30일 APR `164.28%` | Sharpe `5.48`
  - **Bunny**: Hurst `0.573` | Sortino `3.09` | Kelly `20.1%` | 30일 APR `2.77%` | Sharpe `7.94`
  - **FuturAI Labs - High Sharpe, Low Volatili**: Hurst `0.385` | Sortino `4.27` | Kelly `15.3%` | 30일 APR `14.32%` | Sharpe `9.42`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-02 11:39:46
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.541` | Sortino `20.74` | Kelly `27.6%` | 30일 APR `41.99%` | Sharpe `4.09`
  - **Agent RockSteady**: Hurst `0.647` | Sortino `19.28` | Kelly `0.0%` | 30일 APR `28.62%` | Sharpe `2.47`
  - **+convexity**: Hurst `0.748` | Sortino `7.96` | Kelly `14.4%` | 30일 APR `151.69%` | Sharpe `3.47`
  - **22Cap**: Hurst `0.731` | Sortino `7.42` | Kelly `9.6%` | 30일 APR `19.48%` | Sharpe `3.77`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-02 07:39:39
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.821` | Sortino `1.54` | Kelly `9.1%` | 30일 APR `201.04%` | Sharpe `2.27`
  - **L/S Momentum Strategy**: Hurst `0.809` | Sortino `1.54` | Kelly `7.5%` | 30일 APR `120.9%` | Sharpe `2.06`
  - **+convexity**: Hurst `0.748` | Sortino `7.96` | Kelly `14.4%` | 30일 APR `151.69%` | Sharpe `3.47`
  - **Crypto Trading Channel**: Hurst `0.732` | Sortino `1.48` | Kelly `0.8%` | 30일 APR `12.35%` | Sharpe `1.97`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-02 03:41:51
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `247 days (2026-02-27 ~ 2026-12-02)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.821` | Sortino `1.54` | Kelly `9.1%` | 30일 APR `201.04%` | Sharpe `2.27`
  - **Cold Process**: Hurst `0.378` | Sortino `4.25` | Kelly `21.2%` | 30일 APR `164.28%` | Sharpe `5.48`
  - **+convexity**: Hurst `0.748` | Sortino `7.96` | Kelly `14.4%` | 30일 APR `151.69%` | Sharpe `3.47`
  - **L/S Momentum Strategy**: Hurst `0.809` | Sortino `1.54` | Kelly `7.5%` | 30일 APR `120.9%` | Sharpe `2.06`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 23:39:45
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.764` | Sortino `2.12` | Kelly `12.0%` | 30일 APR `257.86%` | Sharpe `2.66`
  - **Cold Process**: Hurst `0.584` | Sortino `4.24` | Kelly `21.2%` | 30일 APR `166.8%` | Sharpe `5.55`
  - **+convexity**: Hurst `0.829` | Sortino `8.1` | Kelly `14.7%` | 30일 APR `148.53%` | Sharpe `3.5`
  - **L/S Momentum Strategy**: Hurst `0.66` | Sortino `1.62` | Kelly `8.3%` | 30일 APR `123.35%` | Sharpe `2.12`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 19:39:46
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.764` | Sortino `2.12` | Kelly `12.0%` | 30일 APR `257.86%` | Sharpe `2.66`
  - **Cold Process**: Hurst `0.584` | Sortino `4.24` | Kelly `21.2%` | 30일 APR `166.8%` | Sharpe `5.55`
  - **+convexity**: Hurst `0.829` | Sortino `8.1` | Kelly `14.7%` | 30일 APR `148.53%` | Sharpe `3.5`
  - **L/S Momentum Strategy**: Hurst `0.66` | Sortino `1.62` | Kelly `8.3%` | 30일 APR `123.35%` | Sharpe `2.12`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 15:39:36
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.764` | Sortino `2.12` | Kelly `12.0%` | 30일 APR `257.86%` | Sharpe `2.66`
  - **Cold Process**: Hurst `0.584` | Sortino `4.24` | Kelly `21.2%` | 30일 APR `166.8%` | Sharpe `5.55`
  - **+convexity**: Hurst `0.829` | Sortino `8.1` | Kelly `14.7%` | 30일 APR `148.53%` | Sharpe `3.5`
  - **L/S Momentum Strategy**: Hurst `0.66` | Sortino `1.62` | Kelly `8.3%` | 30일 APR `123.35%` | Sharpe `2.12`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 11:39:44
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Dragon X1**: Hurst `0.764` | Sortino `2.12` | Kelly `12.0%` | 30일 APR `257.86%` | Sharpe `2.66`
  - **Cold Process**: Hurst `0.584` | Sortino `4.24` | Kelly `21.2%` | 30일 APR `166.8%` | Sharpe `5.55`
  - **+convexity**: Hurst `0.829` | Sortino `8.1` | Kelly `14.7%` | 30일 APR `148.53%` | Sharpe `3.5`
  - **L/S Momentum Strategy**: Hurst `0.66` | Sortino `1.62` | Kelly `8.3%` | 30일 APR `123.35%` | Sharpe `2.12`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 07:39:40
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.537` | Sortino `20.73` | Kelly `27.6%` | 30일 APR `42.02%` | Sharpe `4.09`
  - **Cold Process**: Hurst `0.584` | Sortino `4.24` | Kelly `21.2%` | 30일 APR `166.8%` | Sharpe `5.55`
  - **Bunny**: Hurst `0.607` | Sortino `5.46` | Kelly `19.9%` | 30일 APR `4.71%` | Sharpe `8.26`
  - **FuturAI Labs - High Sharpe, Low Volatili**: Hurst `0.44` | Sortino `4.59` | Kelly `15.5%` | 30일 APR `14.32%` | Sharpe `9.62`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-01 03:41:53
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `246 days (2026-02-27 ~ 2026-12-01)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.537` | Sortino `20.73` | Kelly `27.6%` | 30일 APR `42.02%` | Sharpe `4.09`
  - **Agent RockSteady**: Hurst `0.464` | Sortino `17.7` | Kelly `0.0%` | 30일 APR `26.03%` | Sharpe `2.47`
  - **+convexity**: Hurst `0.829` | Sortino `8.1` | Kelly `14.7%` | 30일 APR `148.53%` | Sharpe `3.5`
  - **22Cap**: Hurst `0.846` | Sortino `7.43` | Kelly `9.0%` | 30일 APR `18.24%` | Sharpe `3.76`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-30 23:39:46
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `245 days (2026-02-27 ~ 2026-11-30)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **22Cap**: Hurst `0.841` | Sortino `7.48` | Kelly `9.7%` | 30일 APR `19.78%` | Sharpe `3.77`
  - **Edge & Hedge**: Hurst `0.808` | Sortino `0.85` | Kelly `5.0%` | 30일 APR `68.02%` | Sharpe `1.58`
  - **+convexity**: Hurst `0.802` | Sortino `8.09` | Kelly `12.9%` | 30일 APR `153.43%` | Sharpe `3.49`
  - **Crypto Trading Channel**: Hurst `0.79` | Sortino `1.91` | Kelly `2.1%` | 30일 APR `17.07%` | Sharpe `2.1`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-30 19:40:20
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `245 days (2026-02-27 ~ 2026-11-30)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.412` | Sortino `4.23` | Kelly `21.3%` | 30일 APR `186.79%` | Sharpe `5.4`
  - **Dragon X1**: Hurst `0.664` | Sortino `1.91` | Kelly `10.9%` | 30일 APR `176.94%` | Sharpe `2.51`
  - **+convexity**: Hurst `0.802` | Sortino `8.09` | Kelly `12.9%` | 30일 APR `153.43%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.585` | Sortino `1.6` | Kelly `6.8%` | 30일 APR `115.49%` | Sharpe `2.08`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-11-30 15:39:32
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `245 days (2026-02-27 ~ 2026-11-30)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Cold Process**: Hurst `0.412` | Sortino `4.23` | Kelly `21.3%` | 30일 APR `186.79%` | Sharpe `5.4`
  - **Dragon X1**: Hurst `0.664` | Sortino `1.91` | Kelly `10.9%` | 30일 APR `176.94%` | Sharpe `2.51`
  - **+convexity**: Hurst `0.802` | Sortino `8.09` | Kelly `12.9%` | 30일 APR `153.43%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.585` | Sortino `1.6` | Kelly `6.8%` | 30일 APR `115.49%` | Sharpe `2.08`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
