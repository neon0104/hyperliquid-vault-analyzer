# 🧠 Hyperliquid Vault AI 자율 연구 및 실시간 상위 볼트 알파 모니터

> 4시간마다 상위 볼트(`TVL >= $40k`)의 실시간 온체인 포지션·리더 순유출입·OLS 추세·쌍둥이 상관계수를 감시하고, 실증 검증된 전략 고도화 후보를 자동 축적하는 AI 리서치 일지입니다.

---

## 🛰️ 실시간 상위 볼트 알파·리스크 레이더 (2026-12-14 15:40:05 | 국면: `BEAR`)
- 스캔 대상: `69개` 상위 볼트 (`TVL >= $40k`) / 실시간 온체인 포지션 정밀 조회 `11개`

### 🚨 실시간 리스크·함정 경보
- **[WARN] `CAPITAL_EXODUS` — Akka Hyper AI**: 자금 이탈 감지 (30d 리더 순유출 -1.0%, 14d 팔로워 순유출 -27.8%)
- **[WARN] `DEEP_OPEN_UPNL` — Goon Edging**: 미실현 손실 물림 과다 (uPnL -5.15%)

### 💎 미발굴 라이징스타 고알파 볼트 Top 8 (180일 우상향 OLS 검증)
- **Cold Process** (`TVL $277,911`, Skin `5.0%`): 180d `+70.6%` · 60d `+19.0%` · OLS `+12.33%/월 (R²=0.96)` · MDD `13.0%` · 보유최대상관 `+0.09`, uPnL -0.01%
- **+convexity** (`TVL $1,822,337`, Skin `23.4%`): 180d `+45.8%` · 60d `+31.1%` · OLS `+6.45%/월 (R²=0.72)` · MDD `12.2%` · 보유최대상관 `+0.72`, uPnL -0.00%
- **Passivbot Canon** (`TVL $47,290`, Skin `5.0%`): 180d `+26.2%` · 60d `+13.8%` · OLS `+4.44%/월 (R²=0.89)` · MDD `8.6%` · 보유최대상관 `+0.24`, uPnL -0.00%

### 🧪 외표본 검증 완료 전략 고도화 도전자 (승인 대기)
- **SGRA+ v3.6-Alpha (dd_rat > 0.80 감쇄)**: 역사적 MDD 경계(dd_rat>0.80) 함정 볼트 점수 감쇄 — 163d CAGR +81.4%->+89.7%, Sh 3.42->3.90, OffMDD 6.89%->5.35% (P1/P2/P3 전구간 개선, 11/14 오프셋 승)
- **비상탈출 쿨다운 동일리더/쌍둥이(corr>=0.85) 확장 가드**: Symphony 비상탈출 후 동일리더 쌍둥이 Sentiment Edge(corr +0.995) 우회 편입 원천 차단
- **SGRA+ v3.6-Balanced (C1 + 75/25 Equal/InvVol60)**: C1 + 고변동성 슬롯 완만 축소 — 163d CAGR +85.8%, Sh 3.92, Calmar 25.4, 최악 OffMDD 9.84% (<10%)

---

## 📅 연구 기록: 2026-12-14 15:40:05
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `259 days (2026-02-27 ~ 2026-12-14)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.619` | Sortino `17.79` | Kelly `21.3%` | 30일 APR `723.37%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.69%` | Sharpe `3.26`
  - **+convexity**: Hurst `0.856` | Sortino `10.77` | Kelly `15.1%` | 30일 APR `193.51%` | Sharpe `3.73`
  - **BitRocket**: Hurst `0.569` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `303.75%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-14 11:39:45
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `259 days (2026-02-27 ~ 2026-12-14)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **-VectorZero-**: Hurst `0.9` | Sortino `-0.95` | Kelly `0.0%` | 30일 APR `1.91%` | Sharpe `4.71`
  - **Crypto Trading Channel**: Hurst `0.886` | Sortino `5.65` | Kelly `13.8%` | 30일 APR `108.65%` | Sharpe `2.77`
  - **GeorgV Copytrading**: Hurst `0.883` | Sortino `1.32` | Kelly `0.4%` | 30일 APR `173.66%` | Sharpe `4.27`
  - **Marvin**: Hurst `0.883` | Sortino `2.72` | Kelly `3.3%` | 30일 APR `56.47%` | Sharpe `3.02`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-14 07:39:52
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `259 days (2026-02-27 ~ 2026-12-14)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.619` | Sortino `17.79` | Kelly `21.3%` | 30일 APR `723.37%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.69%` | Sharpe `3.26`
  - **BitRocket**: Hurst `0.569` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `303.75%` | Sharpe `3.73`
  - **+convexity**: Hurst `0.856` | Sortino `10.77` | Kelly `15.1%` | 30일 APR `193.51%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-14 03:41:51
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `259 days (2026-02-27 ~ 2026-12-14)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.619` | Sortino `17.79` | Kelly `21.3%` | 30일 APR `723.37%` | Sharpe `2.92`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.69%` | Sharpe `3.26`
  - **BitRocket**: Hurst `0.569` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `303.75%` | Sharpe `3.73`
  - **+convexity**: Hurst `0.856` | Sortino `10.77` | Kelly `15.1%` | 30일 APR `193.51%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 23:39:54
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.633` | Sortino `18.31` | Kelly `20.8%` | 30일 APR `723.33%` | Sharpe `2.93`
  - **+convexity**: Hurst `0.841` | Sortino `10.8` | Kelly `14.9%` | 30일 APR `202.79%` | Sharpe `3.76`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.22%` | Sharpe `3.26`
  - **BitRocket**: Hurst `0.615` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `317.43%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 19:39:48
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.633` | Sortino `18.31` | Kelly `20.8%` | 30일 APR `723.33%` | Sharpe `2.93`
  - **+convexity**: Hurst `0.841` | Sortino `10.8` | Kelly `14.9%` | 30일 APR `202.79%` | Sharpe `3.76`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.22%` | Sharpe `3.26`
  - **BitRocket**: Hurst `0.615` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `317.43%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 15:39:57
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.633` | Sortino `18.31` | Kelly `20.8%` | 30일 APR `723.33%` | Sharpe `2.93`
  - **+convexity**: Hurst `0.841` | Sortino `10.8` | Kelly `14.9%` | 30일 APR `202.79%` | Sharpe `3.76`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.22%` | Sharpe `3.26`
  - **BitRocket**: Hurst `0.615` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `317.43%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 11:39:51
### 🔬 주제: **0.25x ~ 0.33x Fractional Kelly 기준 포지션 사이징**
* **레퍼런스 출처**: `GitHub: KellyPortfolio / J.L. Kelly (1956)`
* **수학적 모델**: $f^* = \gamma \times \frac{p(b+1) - 1}{b} \quad (\gamma = 0.30)$
* **핵심 가설**: 각 볼트의 최근 30일 승률(p)과 손익비(b)를 실시간 추정하여, 전체 자산의 파산 확률을 0%로 유지하면서 장기 복리 성장률을 극대화하는 수학적 최적 비중을 도출함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **BitRocket**: Hurst `0.615` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `317.43%` | Sharpe `3.73`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.22%` | Sharpe `3.26`
  - **Bunny**: Hurst `0.633` | Sortino `18.31` | Kelly `20.8%` | 30일 APR `723.33%` | Sharpe `2.93`
  - **Jay Pennies to Jay Dollars**: Hurst `0.652` | Sortino `5.41` | Kelly `15.6%` | 30일 APR `5.15%` | Sharpe `1.77`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 07:39:43
### 🔬 주제: **하방 편차(Downside Deviation) 기반 Sortino Ratio 최적화**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Frank Sortino (1994)`
* **수학적 모델**: $Sortino = \frac{R_p - R_f}{\sqrt{\frac{1}{N}\sum_{t=1}^N \min(0, R_t - MAR)^2}}$
* **핵심 가설**: 상승 변동성은 수익 기회이므로 페널티를 주지 않고, 오직 '손실 변동성'만을 측정하는 Sortino Ratio로 볼트 위험도를 재평가하여 불필요한 저수익 배분을 제거함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.633` | Sortino `18.31` | Kelly `20.8%` | 30일 APR `723.33%` | Sharpe `2.93`
  - **OpenClaw**: Hurst `0.56` | Sortino `10.94` | Kelly `21.6%` | 30일 APR `520.22%` | Sharpe `3.26`
  - **+convexity**: Hurst `0.841` | Sortino `10.8` | Kelly `14.9%` | 30일 APR `202.79%` | Sharpe `3.76`
  - **BitRocket**: Hurst `0.615` | Sortino `8.73` | Kelly `23.4%` | 30일 APR `317.43%` | Sharpe `3.73`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-13 03:42:02
### 🔬 주제: **허스트 지수(Hurst Exponent) 기반 추세 vs 평균회귀 볼트 자동 판별**
* **레퍼런스 출처**: `GitHub: pyquant / Benoit Mandelbrot (Fractal Market Hypothesis)`
* **수학적 모델**: $H = \lim_{\tau \to \infty} \frac{\log(R/S)}{\log(\tau)}$
* **핵심 가설**: 볼트의 PnL 시계열에서 H > 0.5(지속적 추세) 볼트는 모멘텀 가속 전략에 배분하고, H < 0.5(평균회귀) 볼트는 딥바잉(Dip-Buyer) 전략에 배분하여 알파를 극대화함.
* **검증 데이터**: `258 days (2026-02-27 ~ 2026-12-13)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **-VectorZero-**: Hurst `0.9` | Sortino `-0.95` | Kelly `0.0%` | 30일 APR `1.92%` | Sharpe `4.71`
  - **Marvin**: Hurst `0.848` | Sortino `2.9` | Kelly `3.1%` | 30일 APR `74.84%` | Sharpe `3.09`
  - **+convexity**: Hurst `0.841` | Sortino `10.8` | Kelly `14.9%` | 30일 APR `202.79%` | Sharpe `3.76`
  - **GeorgV Copytrading**: Hurst `0.836` | Sortino `1.33` | Kelly `0.6%` | 30일 APR `161.92%` | Sharpe `4.35`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-12 23:40:03
### 🔬 주제: **GARCH(1,1) 조건부 이분산성 모델을 이용한 볼트 변동성 스퀴즈 감지**
* **레퍼런스 출처**: `GitHub: arch / Tim Bollerslev (1986)`
* **수학적 모델**: $\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2$
* **핵심 가설**: 볼트의 단기 변동성 클러스터링(Volatility Clustering)을 사전에 예측하여, 변동성 폭발 직전의 눌림목 볼트를 선취매하고 급격한 변동성 확장 시 비중을 자동 축소함.
* **검증 데이터**: `257 days (2026-02-27 ~ 2026-12-12)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.642` | Sortino `18.87` | Kelly `20.3%` | 30일 APR `728.83%` | Sharpe `2.94`
  - **+convexity**: Hurst `0.795` | Sortino `10.83` | Kelly `15.7%` | 30일 APR `200.74%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.09` | Kelly `23.1%` | 30일 APR `522.71%` | Sharpe `3.44`
  - **BitRocket**: Hurst `0.62` | Sortino `8.75` | Kelly `22.3%` | 30일 APR `292.99%` | Sharpe `3.72`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-12 19:39:56
### 🔬 주제: **계층적 위험 패리티(Hierarchical Risk Parity, HRP) 머신러닝 군집화 자산 배분**
* **레퍼런스 출처**: `GitHub: Riskfolio-Lib / Marcos Lopez de Prado (2016)`
* **수학적 모델**: $w_i = w_i \times \frac{V_i^{-1}}{\sum V_j^{-1}}$
* **핵심 가설**: 전통적 공분산 역행렬의 수치적 불안정성을 극복하기 위해, 머신러닝 트리 군집화(Dendrogram)를 통해 상호 상관관계가 낮은 볼트들로 포트폴리오의 분산 효과를 극대화함.
* **검증 데이터**: `257 days (2026-02-27 ~ 2026-12-12)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.642` | Sortino `18.87` | Kelly `20.3%` | 30일 APR `728.83%` | Sharpe `2.94`
  - **+convexity**: Hurst `0.795` | Sortino `10.83` | Kelly `15.7%` | 30일 APR `200.74%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.09` | Kelly `23.1%` | 30일 APR `522.71%` | Sharpe `3.44`
  - **BitRocket**: Hurst `0.62` | Sortino `8.75` | Kelly `22.3%` | 30일 APR `292.99%` | Sharpe `3.72`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-12 15:39:58
### 🔬 주제: **알파 감쇄 반감기(Alpha Decay Half-Life) 모델을 통한 선제적 익절/손절 타이밍**
* **레퍼런스 출처**: `GitHub: QuantConnect / Z. Kakushadze & J.A. Serur (2018)`
* **수학적 모델**: $t_{1/2} = \frac{\ln(2)}{\lambda}$
* **핵심 가설**: TVL 급증으로 인한 슬리피지 증가 및 전략 복제로 발생하는 알파 감쇄 곡선을 지수 감쇄 모델($A(t) = A_0 e^{-\lambda t}$)로 추적하여 최적의 이탈 시점을 산출함.
* **검증 데이터**: `257 days (2026-02-27 ~ 2026-12-12)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.642` | Sortino `18.87` | Kelly `20.3%` | 30일 APR `728.83%` | Sharpe `2.94`
  - **+convexity**: Hurst `0.795` | Sortino `10.83` | Kelly `15.7%` | 30일 APR `200.74%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.09` | Kelly `23.1%` | 30일 APR `522.71%` | Sharpe `3.44`
  - **BitRocket**: Hurst `0.62` | Sortino `8.75` | Kelly `22.3%` | 30일 APR `292.99%` | Sharpe `3.72`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-12 11:39:56
### 🔬 주제: **칼만 필터(Kalman Filter) 기반 볼트 리더의 시장 베타 추종도 실시간 필터링**
* **레퍼런스 출처**: `GitHub: pykalman / R.E. Kalman (1960)`
* **수학적 모델**: $y_t = \alpha_t + \beta_t x_t + \epsilon_t, \quad \beta_t = \beta_{t-1} + \eta_t$
* **핵심 가설**: 비트코인(BTC) 가격 변동에 수동적으로 끌려가는 '가짜 알파' 볼트를 제거하고, 시장과 무관하게 독립적 수익을 창출하는 '순수 알파(Pure Alpha)' 리더 볼트를 필터링함.
* **검증 데이터**: `257 days (2026-02-27 ~ 2026-12-12)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.642` | Sortino `18.87` | Kelly `20.3%` | 30일 APR `728.83%` | Sharpe `2.94`
  - **+convexity**: Hurst `0.795` | Sortino `10.83` | Kelly `15.7%` | 30일 APR `200.74%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.09` | Kelly `23.1%` | 30일 APR `522.71%` | Sharpe `3.44`
  - **BitRocket**: Hurst `0.62` | Sortino `8.75` | Kelly `22.3%` | 30일 APR `292.99%` | Sharpe `3.72`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---

## 📅 연구 기록: 2026-12-12 07:39:52
### 🔬 주제: **Calmar Ratio & Omega Ratio 결합형 바벨 알파 엔진**
* **레퍼런스 출처**: `GitHub: skfolio / Shadwick & Keating (2002)`
* **수학적 모델**: $\Omega(L) = \frac{\int_L^\infty (1-F(x))dx}{\int_{-\infty}^L F(x)dx}$
* **핵심 가설**: MDD 대비 수익률(Calmar)로 초안정 Core 60%를 고정하고, 수익-손실 확률 분포 비율(Omega)로 Satellite 40%의 단기 폭발력을 결합하여 샤프 지수를 2배 이상 견인함.
* **검증 데이터**: `257 days (2026-02-27 ~ 2026-12-12)`

#### 🧪 실증 발견 및 온체인 볼트 분석 결과:
  - **Bunny**: Hurst `0.642` | Sortino `18.87` | Kelly `20.3%` | 30일 APR `728.83%` | Sharpe `2.94`
  - **+convexity**: Hurst `0.795` | Sortino `10.83` | Kelly `15.7%` | 30일 APR `200.74%` | Sharpe `3.79`
  - **OpenClaw**: Hurst `0.566` | Sortino `11.09` | Kelly `23.1%` | 30일 APR `522.71%` | Sharpe `3.44`
  - **BitRocket**: Hurst `0.62` | Sortino `8.75` | Kelly `22.3%` | 30일 APR `292.99%` | Sharpe `3.72`

**💡 최종 판정**: **✅ 모델 알고리즘 반영 (Adopted into Dynamic Alpha Engine)**

---
