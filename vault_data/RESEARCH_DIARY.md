# 🧠 Hyperliquid Vault AI 자율 연구 및 실시간 상위 볼트 알파 모니터

> 4시간마다 상위 볼트(`TVL >= $40k`)의 실시간 온체인 포지션·리더 순유출입·OLS 추세·쌍둥이 상관계수를 감시하고, 실증 검증된 전략 고도화 후보를 자동 축적하는 AI 리서치 일지입니다.

---

## 🛰️ 실시간 상위 볼트 알파·리스크 레이더 (2026-12-21 07:40:06 | 국면: `BULL`)
- 스캔 대상: `72개` 상위 볼트 (`TVL >= $40k`) / 실시간 온체인 포지션 정밀 조회 `12개`

### 🚨 실시간 리스크·함정 경보
- **[WARN] `HIGH_MARGIN_USAGE` — Edge & Hedge**: 온체인 증거금 사용률 과다 (45.4%, 총레버리지 2.96x)
- **[CRITICAL] `CHRONIC_BLEEDER_OR_MDD_BREAK` — Symphony**: 역사적 MDD 경계/만성 하락 위험 (dd_rat 0.99, 180d -3.0%, OLS180 -1.20%/월 R²=0.46)
- **[WARN] `CAPITAL_EXODUS` — Symphony**: 자금 이탈 감지 (30d 리더 순유출 -24.4%, 14d 팔로워 순유출 +0.1%)

### 💎 미발굴 라이징스타 고알파 볼트 Top 8 (180일 우상향 OLS 검증)
- **Cold Process** (`TVL $282,467`, Skin `5.0%`): 180d `+69.7%` · 60d `+18.7%` · OLS `+12.49%/월 (R²=0.97)` · MDD `13.0%` · 보유최대상관 `-0.03`, uPnL +0.02%
- **+convexity** (`TVL $1,888,488`, Skin `22.5%`): 180d `+44.5%` · 60d `+30.8%` · OLS `+7.23%/월 (R²=0.76)` · MDD `12.2%` · 보유최대상관 `+0.71`, uPnL -0.02%
- **Passivbot Canon** (`TVL $47,413`, Skin `5.0%`): 180d `+27.7%` · 60d `+11.8%` · OLS `+4.80%/월 (R²=0.91)` · MDD `8.6%` · 보유최대상관 `+0.12`, uPnL -0.04%
- **FuturAI Labs - High Sharpe, Medium Volat** (`TVL $292,001`, Skin `5.0%`): 180d `+24.6%` · 60d `+18.9%` · OLS `+3.13%/월 (R²=0.56)` · MDD `6.5%` · 보유최대상관 `+0.43`, uPnL +1.80%
- **Edge & Hedge** (`TVL $561,082`, Skin `87.3%`): 180d `+14.1%` · 60d `+6.8%` · OLS `+2.55%/월 (R²=0.66)` · MDD `23.5%` · 보유최대상관 `+0.05`, uPnL +3.61%

### 🎯 저점 하방이격 턴어라운드 감지
- **FuturAI Labs - High Sharpe, Low Volatili**: 7d `+0.09%` 반등 · 60d 하방이격 `79%` · OLS180 `+1.18%/월` · dd_rat `0.21`

### 🧪 외표본 검증 완료 전략 고도화 도전자 (승인 대기)
- **SGRA+ v3.6-Alpha (dd_rat > 0.80 감쇄)**: 역사적 MDD 경계(dd_rat>0.80) 함정 볼트 점수 감쇄 — 163d CAGR +81.4%->+89.7%, Sh 3.42->3.90, OffMDD 6.89%->5.35% (P1/P2/P3 전구간 개선, 11/14 오프셋 승)
- **비상탈출 쿨다운 동일리더/쌍둥이(corr>=0.85) 확장 가드**: Symphony 비상탈출 후 동일리더 쌍둥이 Sentiment Edge(corr +0.995) 우회 편입 원천 차단
- **SGRA+ v3.6-Balanced (C1 + 75/25 Equal/InvVol60)**: C1 + 고변동성 슬롯 완만 축소 — 163d CAGR +85.8%, Sh 3.92, Calmar 25.4, 최악 OffMDD 9.84% (<10%)

---

## 📅 연구 기록: 2026-12-21 07:40:06
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `266 days (2026-02-27 ~ 2026-12-21)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.603` | Sortino `21.31` | Kelly `22.9%` | 30일 APR `710.82%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.528` | Sortino `10.99` | Kelly `23.1%` | 30일 APR `493.34%` | Sharpe `3.41`
  - **BitRocket**: Hurst `0.574` | Sortino `7.4` | Kelly `20.1%` | 30일 APR `247.67%` | Sharpe `3.72`
  - **GeorgV Copytrading**: Hurst `0.638` | Sortino `1.76` | Kelly `2.8%` | 30일 APR `252.63%` | Sharpe `4.34`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-21 03:42:23
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `266 days (2026-02-27 ~ 2026-12-21)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.603` | Sortino `21.31` | Kelly `22.9%` | 30일 APR `710.82%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.528` | Sortino `10.99` | Kelly `23.1%` | 30일 APR `493.34%` | Sharpe `3.41`
  - **BitRocket**: Hurst `0.574` | Sortino `7.4` | Kelly `20.1%` | 30일 APR `247.67%` | Sharpe `3.72`
  - **GeorgV Copytrading**: Hurst `0.638` | Sortino `1.76` | Kelly `2.8%` | 30일 APR `252.63%` | Sharpe `4.34`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 23:39:56
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.532` | Sortino `10.86` | Kelly `21.4%` | 30일 APR `495.88%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.6` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `720.44%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.575` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `250.14%` | Sharpe `3.71`
  - **GeorgV Copytrading**: Hurst `0.581` | Sortino `1.56` | Kelly `2.2%` | 30일 APR `225.71%` | Sharpe `4.32`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 19:40:05
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.532` | Sortino `10.86` | Kelly `21.4%` | 30일 APR `495.88%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.6` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `720.44%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.575` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `250.14%` | Sharpe `3.71`
  - **GeorgV Copytrading**: Hurst `0.581` | Sortino `1.56` | Kelly `2.2%` | 30일 APR `225.71%` | Sharpe `4.32`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 15:40:24
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.6` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `720.44%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.532` | Sortino `10.86` | Kelly `21.4%` | 30일 APR `495.88%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.575` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `250.14%` | Sharpe `3.71`
  - **Passivbot Canon**: Hurst `0.603` | Sortino `9.56` | Kelly `18.9%` | 30일 APR `71.49%` | Sharpe `6.64`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 11:39:55
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.6` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `720.44%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.532` | Sortino `10.86` | Kelly `21.4%` | 30일 APR `495.88%` | Sharpe `3.37`
  - **+convexity**: Hurst `0.735` | Sortino `10.37` | Kelly `14.1%` | 30일 APR `112.48%` | Sharpe `3.71`
  - **Passivbot Canon**: Hurst `0.603` | Sortino `9.56` | Kelly `18.9%` | 30일 APR `71.49%` | Sharpe `6.64`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 07:39:51
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Gucky_1coin_1dot5x**: Hurst `0.9` | Sortino `0.24` | Kelly `0.0%` | 30일 APR `2.41%` | Sharpe `3.79`
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `4.0%` | Sharpe `-2.26`
  - **Hype $1 Club**: Hurst `0.853` | Sortino `3.63` | Kelly `0.0%` | 30일 APR `128.93%` | Sharpe `4.12`
  - **Stratwise Multi-Asset Public**: Hurst `0.843` | Sortino `-0.12` | Kelly `0.0%` | 30일 APR `13.42%` | Sharpe `0.98`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-20 03:42:11
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `265 days (2026-02-27 ~ 2026-12-20)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.532` | Sortino `10.86` | Kelly `21.4%` | 30일 APR `495.88%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.6` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `720.44%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.575` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `250.14%` | Sharpe `3.71`
  - **GeorgV Copytrading**: Hurst `0.581` | Sortino `1.56` | Kelly `2.2%` | 30일 APR `225.71%` | Sharpe `4.32`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 23:39:52
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.568` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `284.21%` | Sharpe `3.75`
  - **GeorgV Copytrading**: Hurst `0.563` | Sortino `1.43` | Kelly `1.4%` | 30일 APR `202.33%` | Sharpe `4.25`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 19:39:52
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.568` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `284.21%` | Sharpe `3.75`
  - **GeorgV Copytrading**: Hurst `0.563` | Sortino `1.43` | Kelly `1.4%` | 30일 APR `202.33%` | Sharpe `4.25`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 15:40:02
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.568` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `284.21%` | Sharpe `3.75`
  - **GeorgV Copytrading**: Hurst `0.563` | Sortino `1.43` | Kelly `1.4%` | 30일 APR `202.33%` | Sharpe `4.25`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 11:39:50
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **BitRocket**: Hurst `0.568` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `284.21%` | Sharpe `3.75`
  - **GeorgV Copytrading**: Hurst `0.563` | Sortino `1.43` | Kelly `1.4%` | 30일 APR `202.33%` | Sharpe `4.25`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 07:39:49
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **BitRocket**: Hurst `0.568` | Sortino `7.38` | Kelly `20.1%` | 30일 APR `284.21%` | Sharpe `3.75`
  - **Passivbot Canon**: Hurst `0.662` | Sortino `9.57` | Kelly `19.0%` | 30일 APR `72.42%` | Sharpe `6.64`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-19 03:41:51
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `264 days (2026-02-27 ~ 2026-12-19)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.582` | Sortino `11.14` | Kelly `26.6%` | 30일 APR `721.03%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.52` | Sortino `10.86` | Kelly `23.1%` | 30일 APR `497.43%` | Sharpe `3.37`
  - **+convexity**: Hurst `0.731` | Sortino `10.49` | Kelly `14.2%` | 30일 APR `127.27%` | Sharpe `3.73`
  - **Passivbot Canon**: Hurst `0.662` | Sortino `9.57` | Kelly `19.0%` | 30일 APR `72.42%` | Sharpe `6.64`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-18 23:39:50
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `263 days (2026-02-27 ~ 2026-12-18)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Helios Alpha V2**: Hurst `0.867` | Sortino `-6.58` | Kelly `0.0%` | 30일 APR `2.56%` | Sharpe `-2.2`
  - **Quantitative Market Neutral Strategy**: Hurst `0.84` | Sortino `2.75` | Kelly `9.5%` | 30일 APR `40.71%` | Sharpe `3.35`
  - **Abs Return Sophon Quant**: Hurst `0.807` | Sortino `-0.04` | Kelly `3.0%` | 30일 APR `19.91%` | Sharpe `-1.65`
  - **L/S Momentum Strategy**: Hurst `0.785` | Sortino `1.91` | Kelly `10.1%` | 30일 APR `53.25%` | Sharpe `2.19`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
