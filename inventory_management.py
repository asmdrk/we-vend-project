import pandas as pd
import numpy as np

SHIPPING_TIME = 5
BUFFER = 2 # safety buffer (i.e. order extra to cover an additional two days in case of delays)
LEAD_TIME = SHIPPING_TIME + BUFFER
SAFETY_FACTOR = 0.1 

# get sales rate for different products using last months sales as reference.
# for established products this is fine but for new products a smaller window might be better (7-14 days)
def compute_sales_rate(sales_df, window_days=30):
    product_id = sales_df['product_id']
    date_cols = sales_df.drop(columns=["product_id"])

    # reshape data
    long_df = (date_cols
               .assign(**{"product_id": product_id})
               .melt(id_vars=["product_id"],
                     var_name='date',
                     value_name='units_sold'))
    long_df['date'] = pd.to_datetime(long_df['date'])

    # average per day i.e. sales_rate
    avg_sales = (long_df
                 .groupby("product_id")['units_sold']
                 .mean()
                 .reset_index()
                 .rename(columns={'units_sold': 'sales_rate'}))

    return avg_sales

# identify which products have low stock taking their sales into account
def flag_reorders(stock_df, rates_df):
    df = stock_df.merge(rates_df, on="product_id", how='left')
    df['days_until_stockout'] = np.where(
        (df["sales_rate"] > 0),
        df["stock"] / df["sales_rate"],
        np.inf  # If rate is zero, dont reorder (prevent orders for inactive products)
    )

    reorder_threshold = LEAD_TIME
    df['reorder_flag'] = df['days_until_stockout'] <= reorder_threshold

    return df

# use sales_rate to calculate reorder amount. If stock check/ordering is done on specific days that needs to be considered,
# right now it assumes that ordering/checks are done daily
def compute_order_qty(products_df, min_order=0):

    products_df['target_level'] = products_df["sales_rate"] * LEAD_TIME
    products_df['order_qty'] = round(np.maximum(0, products_df['target_level'] - products_df["stock"]), -1)

    if min_order > 0:
        products_df['order_qty'] = np.ceil(products_df['order_qty'] / min_order) * min_order
    print(products_df)
    return products_df[["product_id", "stock", "sales_rate", 'target_level', 'order_qty']]

