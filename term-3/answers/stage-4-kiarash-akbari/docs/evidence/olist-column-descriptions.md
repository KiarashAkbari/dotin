# Olist column descriptions, as Kaggle shows them (witness (a), checklist 4.3)

Source: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/data -- the dataset's web "Data" tab, Detail view of each file's preview.
Copied 2026-11-29 by the agent's browser, without a Kaggle sign-in. Kaggle's Summary panel reports 9 files and 52 columns; the nine tables below hold 5 + 5 + 7 + 5 + 7 + 8 + 9 + 4 + 2 = 52 rows, and every column shown carried a description.

What is edited and what is not:

* Each description is verbatim, Kaggle's spelling and punctuation included ("splitted", "handled to the logistic partner", the column names `product_name_lenght` and `product_description_lenght`).
* Kaggle prefixes every column name in the Detail view with the name of a Material icon glyph (`vpn_key`, `grid_3x3`, `text_format`, `calendar_today`); those words are rendering, not part of the column name, and are left out.
* Column names are the CSV headers, not the database's. Stage 1's loader maps the two `*_lenght` headers to `product_name_length` and `product_description_length` (`../stage-1-kiarash-akbari/src/data_factory/database.py`, `COLUMN_ALIASES`), which is how `column_audit.csv` names them. `olist.geolocation.geolocation_id` is an identity column stage 2's DDL adds; it is in no CSV, Kaggle does not describe it, and its audit row says "(a) not available".

This file is witness (a) only: what the publisher says a column *means*. It says nothing about when a column is filled relative to `order_approved_at`; that is witness (b), and no verdict in `column_audit.csv` was changed because of anything written here.

## `olist_customers_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `customer_id` | key to the orders dataset. Each order has a unique customer_id. |
| `customer_unique_id` | unique identifier of a customer. |
| `customer_zip_code_prefix` | first five digits of customer zip code |
| `customer_city` | customer city name |
| `customer_state` | customer state |

## `olist_geolocation_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `geolocation_zip_code_prefix` | first 5 digits of zip code |
| `geolocation_lat` | latitude |
| `geolocation_lng` | longitude |
| `geolocation_city` | city name |
| `geolocation_state` | state |

## `olist_order_items_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `order_id` | order unique identifier |
| `order_item_id` | sequential number identifying number of items included in the same order. |
| `product_id` | product unique identifier |
| `seller_id` | seller unique identifier |
| `shipping_limit_date` | Shows the seller shipping limit date for handling the order over to the logistic partner. |
| `price` | item price |
| `freight_value` | item freight value item (if an order has more than one item the freight value is splitted between items) |

## `olist_order_payments_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `order_id` | unique identifier of an order. |
| `payment_sequential` | a customer may pay an order with more than one payment method. If he does so, a sequence will be created to accommodate all payments. |
| `payment_type` | method of payment chosen by the customer. |
| `payment_installments` | number of installments chosen by the customer. |
| `payment_value` | transaction value. |

## `olist_order_reviews_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `review_id` | unique review identifier |
| `order_id` | unique order identifier |
| `review_score` | Note ranging from 1 to 5 given by the customer on a satisfaction survey. |
| `review_comment_title` | Comment title from the review left by the customer, in Portuguese. |
| `review_comment_message` | Comment message from the review left by the customer, in Portuguese. |
| `review_creation_date` | Shows the date in which the satisfaction survey was sent to the customer. |
| `review_answer_timestamp` | Shows satisfaction survey answer timestamp. |

## `olist_orders_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `order_id` | unique identifier of the order. |
| `customer_id` | key to the customer dataset. Each order has a unique customer_id. |
| `order_status` | Reference to the order status (delivered, shipped, etc). |
| `order_purchase_timestamp` | Shows the purchase timestamp. |
| `order_approved_at` | Shows the payment approval timestamp. |
| `order_delivered_carrier_date` | Shows the order posting timestamp. When it was handled to the logistic partner. |
| `order_delivered_customer_date` | Shows the actual order delivery date to the customer. |
| `order_estimated_delivery_date` | Shows the estimated delivery date that was informed to customer at the purchase moment. |

## `olist_products_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `product_id` | unique product identifier |
| `product_category_name` | root category of product, in Portuguese. |
| `product_name_lenght` | number of characters extracted from the product name. |
| `product_description_lenght` | number of characters extracted from the product description. |
| `product_photos_qty` | number of product published photos |
| `product_weight_g` | product weight measured in grams. |
| `product_length_cm` | product length measured in centimeters. |
| `product_height_cm` | product height measured in centimeters. |
| `product_width_cm` | product width measured in centimeters. |

## `olist_sellers_dataset.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `seller_id` | seller unique identifier |
| `seller_zip_code_prefix` | first 5 digits of seller zip code |
| `seller_city` | seller city name |
| `seller_state` | seller state |

## `product_category_name_translation.csv`

| column | Kaggle description (verbatim) |
| --- | --- |
| `product_category_name` | category name in Portuguese |
| `product_category_name_english` | category name in English |
