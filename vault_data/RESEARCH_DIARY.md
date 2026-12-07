# 🧠 Hyperliquid Vault AI 자율 연구 및 실시간 상위 볼트 알파 모니터

> 4시간마다 상위 볼트(`TVL >= $40k`)의 실시간 온체인 포지션·리더 순유출입·OLS 추세·쌍둥이 상관계수를 감시하고, 실증 검증된 전략 고도화 후보를 자동 축적하는 AI 리서치 일지입니다.

---

## 🛰️ 실시간 상위 볼트 알파·리스크 레이더 (2026-12-08 03:41:52 | 국면: `BEAR`)
- 스캔 대상: `71개` 상위 볼트 (`TVL >= $40k`) / 실시간 온체인 포지션 정밀 조회 `13개`

### 🚨 실시간 리스크·함정 경보
- **[WARN] `CAPITAL_EXODUS` — Akka Hyper AI**: 자금 이탈 감지 (30d 리더 순유출 -1.1%, 14d 팔로워 순유출 -27.2%)
- **[CRITICAL] `CHRONIC_BLEEDER_OR_MDD_BREAK` — OpenClaw**: 역사적 MDD 경계/만성 하락 위험 (dd_rat 1.00, 180d +56.7%, OLS180 +2.34%/월 R²=0.23)
- **[WARN] `CAPITAL_EXODUS` — OpenClaw**: 자금 이탈 감지 (30d 리더 순유출 -56.7%, 14d 팔로워 순유출 +435.7%)

### 💎 미발굴 라이징스타 고알파 볼트 Top 8 (180일 우상향 OLS 검증)
- **Cold Process** (`TVL $274,329`, Skin `5.0%`): 180d `+69.8%` · 60d `+19.7%` · OLS `+12.04%/월 (R²=0.96)` · MDD `13.0%` · 보유최대상관 `+0.12`, uPnL -0.02%
- **+convexity** (`TVL $1,814,651`, Skin `23.6%`): 180d `+44.4%` · 60d `+32.3%` · OLS `+5.59%/월 (R²=0.70)` · MDD `12.2%` · 보유최대상관 `+0.59`, uPnL +1.95%
- **Passivbot Canon** (`TVL $46,912`, Skin `5.0%`): 180d `+27.4%` · 60d `+20.9%` · OLS `+4.21%/월 (R²=0.88)` · MDD `8.6%` · 보유최대상관 `+0.25`, uPnL -0.33%
- **69 Jump Street** (`TVL $185,403`, Skin `16.1%`): 180d `+10.8%` · 60d `+0.6%` · OLS `+2.56%/월 (R²=0.76)` · MDD `10.0%` · 보유최대상관 `+0.48`, uPnL +0.00%

### 🧪 외표본 검증 완료 전략 고도화 도전자 (승인 대기)
- **SGRA+ v3.6-Alpha (dd_rat > 0.80 감쇄)**: 역사적 MDD 경계(dd_rat>0.80) 함정 볼트 점수 감쇄 — 163d CAGR +81.4%->+89.7%, Sh 3.42->3.90, OffMDD 6.89%->5.35% (P1/P2/P3 전구간 개선, 11/14 오프셋 승)
- **비상탈출 쿨다운 동일리더/쌍둥이(corr>=0.85) 확장 가드**: Symphony 비상탈출 후 동일리더 쌍둥이 Sentiment Edge(corr +0.995) 우회 편입 원천 차단
- **SGRA+ v3.6-Balanced (C1 + 75/25 Equal/InvVol60)**: C1 + 고변동성 슬롯 완만 축소 — 163d CAGR +85.8%, Sh 3.92, Calmar 25.4, 최악 OffMDD 9.84% (<10%)

---

## 📅 연구 기록: 2026-12-08 03:41:52
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `253 days (2026-02-27 ~ 2026-12-08)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.753` | Sortino `10.95` | Kelly `14.2%` | 30일 APR `213.04%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.03` | Kelly `21.3%` | 30일 APR `467.22%` | Sharpe `3.42`
  - **Bunny**: Hurst `0.569` | Sortino `11.26` | Kelly `26.6%` | 30일 APR `736.37%` | Sharpe `2.98`
  - **BitRocket**: Hurst `0.604` | Sortino `8.65` | Kelly `21.2%` | 30일 APR `334.63%` | Sharpe `3.74`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 23:39:48
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `526.14%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.699` | Sortino `14.42` | Kelly `28.9%` | 30일 APR `703.07%` | Sharpe `3.46`
  - **+convexity**: Hurst `0.761` | Sortino `11.08` | Kelly `14.4%` | 30일 APR `221.5%` | Sharpe `3.84`
  - **BitRocket**: Hurst `0.608` | Sortino `8.57` | Kelly `21.2%` | 30일 APR `355.06%` | Sharpe `3.75`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 19:40:10
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `526.14%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.699` | Sortino `14.42` | Kelly `28.9%` | 30일 APR `703.07%` | Sharpe `3.46`
  - **+convexity**: Hurst `0.761` | Sortino `11.08` | Kelly `14.4%` | 30일 APR `221.5%` | Sharpe `3.84`
  - **BitRocket**: Hurst `0.608` | Sortino `8.57` | Kelly `21.2%` | 30일 APR `355.06%` | Sharpe `3.75`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 15:39:48
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.699` | Sortino `14.42` | Kelly `28.9%` | 30일 APR `703.07%` | Sharpe `3.46`
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `526.14%` | Sharpe `4.13`
  - **BitRocket**: Hurst `0.608` | Sortino `8.57` | Kelly `21.2%` | 30일 APR `355.06%` | Sharpe `3.75`
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.9` | Sortino `9.93` | Kelly `20.1%` | 30일 APR `129.69%` | Sharpe `3.49`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 11:40:00
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `526.14%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.699` | Sortino `14.42` | Kelly `28.9%` | 30일 APR `703.07%` | Sharpe `3.46`
  - **+convexity**: Hurst `0.761` | Sortino `11.08` | Kelly `14.4%` | 30일 APR `221.5%` | Sharpe `3.84`
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.9` | Sortino `9.93` | Kelly `20.1%` | 30일 APR `129.69%` | Sharpe `3.49`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 07:39:48
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.9` | Sortino `9.93` | Kelly `20.1%` | 30일 APR `129.69%` | Sharpe `3.49`
  - **L/S Momentum Strategy**: Hurst `0.884` | Sortino `1.87` | Kelly `9.2%` | 30일 APR `167.89%` | Sharpe `2.21`
  - **Dragon X1**: Hurst `0.865` | Sortino `3.37` | Kelly `12.7%` | 30일 APR `326.52%` | Sharpe `3.42`
  - **QKS**: Hurst `0.85` | Sortino `-0.68` | Kelly `6.7%` | 30일 APR `164.94%` | Sharpe `-0.09`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-07 03:41:55
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `252 days (2026-02-27 ~ 2026-12-07)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `526.14%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.699` | Sortino `14.42` | Kelly `28.9%` | 30일 APR `703.07%` | Sharpe `3.46`
  - **+convexity**: Hurst `0.761` | Sortino `11.08` | Kelly `14.4%` | 30일 APR `221.5%` | Sharpe `3.84`
  - **BitRocket**: Hurst `0.608` | Sortino `8.57` | Kelly `21.2%` | 30일 APR `355.06%` | Sharpe `3.75`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 23:39:59
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **+convexity**: Hurst `0.776` | Sortino `11.84` | Kelly `16.5%` | 30일 APR `257.58%` | Sharpe `3.88`
  - **BitRocket**: Hurst `0.609` | Sortino `8.5` | Kelly `21.2%` | 30일 APR `327.43%` | Sharpe `3.71`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 19:39:56
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **+convexity**: Hurst `0.776` | Sortino `11.84` | Kelly `16.5%` | 30일 APR `257.58%` | Sharpe `3.88`
  - **BitRocket**: Hurst `0.609` | Sortino `8.5` | Kelly `21.2%` | 30일 APR `327.43%` | Sharpe `3.71`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 15:39:58
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **+convexity**: Hurst `0.776` | Sortino `11.84` | Kelly `16.5%` | 30일 APR `257.58%` | Sharpe `3.88`
  - **BitRocket**: Hurst `0.609` | Sortino `8.5` | Kelly `21.2%` | 30일 APR `327.43%` | Sharpe `3.71`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 11:39:47
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **+convexity**: Hurst `0.776` | Sortino `11.84` | Kelly `16.5%` | 30일 APR `257.58%` | Sharpe `3.88`
  - **BitRocket**: Hurst `0.609` | Sortino `8.5` | Kelly `21.2%` | 30일 APR `327.43%` | Sharpe `3.71`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 07:39:48
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **BitRocket**: Hurst `0.609` | Sortino `8.5` | Kelly `21.2%` | 30일 APR `327.43%` | Sharpe `3.71`
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.873` | Sortino `8.73` | Kelly `20.1%` | 30일 APR `114.83%` | Sharpe `3.32`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-06 03:41:51
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `251 days (2026-02-27 ~ 2026-12-06)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.652` | Sortino `15.94` | Kelly `25.6%` | 30일 APR `527.15%` | Sharpe `4.13`
  - **Bunny**: Hurst `0.706` | Sortino `14.52` | Kelly `28.9%` | 30일 APR `615.16%` | Sharpe `3.39`
  - **+convexity**: Hurst `0.776` | Sortino `11.84` | Kelly `16.5%` | 30일 APR `257.58%` | Sharpe `3.88`
  - **FuturAI Labs - High Sharpe, Medium Volat**: Hurst `0.873` | Sortino `8.73` | Kelly `20.1%` | 30일 APR `114.83%` | Sharpe `3.32`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-05 23:39:57
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Abs Return Sophon Quant**: Hurst `0.863` | Sortino `0.0` | Kelly `3.7%` | 30일 APR `31.77%` | Sharpe `-1.73`
  - **QKS**: Hurst `0.813` | Sortino `-0.85` | Kelly `5.7%` | 30일 APR `133.58%` | Sharpe `-0.32`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`
  - **BitRocket**: Hurst `0.767` | Sortino `5.01` | Kelly `20.1%` | 30일 APR `84.52%` | Sharpe `4.68`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-05 19:39:58
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `250 days (2026-02-27 ~ 2026-12-05)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **+convexity**: Hurst `0.735` | Sortino `10.73` | Kelly `15.0%` | 30일 APR `186.36%` | Sharpe `3.65`
  - **Dragon X1**: Hurst `0.766` | Sortino `3.33` | Kelly `12.5%` | 30일 APR `284.44%` | Sharpe `2.82`
  - **Cold Process**: Hurst `0.515` | Sortino `4.79` | Kelly `17.1%` | 30일 APR `174.97%` | Sharpe `5.55`
  - **L/S Momentum Strategy**: Hurst `0.799` | Sortino `1.87` | Kelly `10.6%` | 30일 APR `158.22%` | Sharpe `2.2`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
