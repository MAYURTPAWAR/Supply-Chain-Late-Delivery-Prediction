# Supply Chain Late Delivery Prediction

An end-to-end analytics and machine-learning project that studies delivery performance and estimates whether an order is likely to arrive late. It combines data cleaning, exploratory analysis, feature engineering, model evaluation, and SQL business questions.

## Business objective
Help supply-chain teams identify late-delivery risk earlier, understand operational drivers, and prioritize orders for intervention.

## Technology
- Python, pandas, NumPy, scikit-learn, Matplotlib, Seaborn
- SQL (portable analytical queries)

## Dataset
This project is designed for the public **DataCo Smart Supply Chain** dataset (commonly distributed as `DataCoSupplyChainDataset.csv`). Obtain it from its authorized public source and place the CSV in `data/raw/`. The dataset is not included in this repository.

The training script accepts common DataCo column names such as `Late_delivery_risk`, `Days for shipping (real)`, `Days for shipment (scheduled)`, `Order Item Quantity`, `Order Item Discount`, `Order Item Product Price`, `Category Name`, `Market`, `Order Region`, `Shipping Mode`, and `Type`.

## Run
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
python src/train_model.py --data data/raw/DataCoSupplyChainDataset.csv
```

The script prints class balance, a classification report, ROC-AUC (when calculable), and the most influential model features. It saves evaluation outputs under `outputs/`.

## SQL analysis
Load the dataset into a table named `supply_chain_orders` in your SQL database, then adapt/run `sql/analysis.sql`. The queries examine late-delivery rate by shipping mode, market, region, and product category.

## Project workflow
1. Validate and clean relevant columns.
2. Create operational features without using post-delivery information as predictors.
3. Split data using a stratified train/test split.
4. Train a balanced Random Forest baseline.
5. Evaluate precision, recall, F1, and ROC-AUC.
6. Review feature importance and SQL-based business trends.

## Important note
This is a portfolio project and baseline model, not a production decision system. Results depend on the dataset version and should be validated for leakage, fairness, and performance before operational use.
