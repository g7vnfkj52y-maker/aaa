import pandas as pd


def add_byn(byn, df):
    byn /= 0.8
    df['здоровье'] += byn * 0.05
    df['еда обычная'] += byn * 0.25
    df['перекусы в универе'] += byn * 0.08
    df['кафе'] += byn * 0.08
    df['развлечения'] += byn * 0.03
    df['приятные мелочи и не только'] += byn * 0.07
    df['проездной'] += byn * 0.09
    df['спотик'] += byn * 0.01
    df['деньги на интернет'] += byn * 0.02
    df['деньги на телефон'] += byn * 0.04
    df['коммуналка'] += byn * 0.05
    df['быт'] += byn * 0.03

def add_usd(usd, df):
    df['на квартиру'] += usd * 0.75
    df['на отдых'] += usd * 0.25

df_money = pd.read_csv('money.csv')

add_byn(31.91, df_money)
add_usd(2.7, df_money)

df_money.to_csv('money.csv', index=False)

