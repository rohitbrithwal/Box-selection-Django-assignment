# Test Run Output

> This must be a REAL run you performed locally (or a GitHub Actions link),
> not AI-generated. A `.github/workflows/tests.yml` is included in this repo
> so you can just push to GitHub and link the Actions run instead of pasting
> output here, if you prefer.

Run locally with:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py test -v 2
```

Paste the real terminal output below:

```
(.venv) PS C:\Users\rohit\demo project\box_selector_project> python manage.py test -v 2
Found 17 test(s).
Creating test database for alias 'default' ('file:memorydb_default?mode=memory&cache=shared')...
Operations to perform:
  Synchronize unmigrated apps: messages, rest_framework, staticfiles
  Apply all migrations: admin, auth, boxes, contenttypes, sessions
Synchronizing apps without migrations:
  Creating tables...
    Running deferred SQL...
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  Applying admin.0001_initial... OK
  Applying admin.0002_logentry_remove_auto_add... OK
  Applying admin.0003_logentry_add_action_flag_choices... OK
  Applying contenttypes.0002_remove_content_type_name... OK
  Applying auth.0002_alter_permission_name_max_length... OK
  Applying auth.0003_alter_user_email_max_length... OK
  Applying auth.0004_alter_user_username_opts... OK
  Applying auth.0005_alter_user_last_login_null... OK
  Applying auth.0006_require_contenttypes_0002... OK
  Applying auth.0007_alter_validators_add_error_messages... OK
  Applying auth.0008_alter_user_username_max_length... OK
  Applying auth.0009_alter_user_last_name_max_length... OK
  Applying auth.0010_alter_group_name_max_length... OK
  Applying auth.0011_update_proxy_permissions... OK
  Applying auth.0012_alter_user_first_name_max_length... OK
  Applying boxes.0001_initial... OK
  Applying sessions.0001_initial... OK
System check identified no issues (0 silenced).
test_product_fits_exactly (boxes.tests.BoxFitLogicTests.test_product_fits_exactly) ... ok
test_product_fits_via_rotation (boxes.tests.BoxFitLogicTests.test_product_fits_via_rotation) ... ok
test_product_fits_when_dimensions_smaller (boxes.tests.BoxFitLogicTests.test_product_fits_when_dimensions_smaller) ... ok
test_product_too_large_rejected (boxes.tests.BoxFitLogicTests.test_product_too_large_rejected) ... ok
test_product_and_box_list_endpoints (boxes.tests.RecommendBoxAPITests.test_product_and_box_list_endpoints) ... ok
test_recommend_box_endpoint_invalid_product (boxes.tests.RecommendBoxAPITests.test_recommend_box_endpoint_invalid_product) ... ok
test_recommend_box_endpoint_no_fit (boxes.tests.RecommendBoxAPITests.test_recommend_box_endpoint_no_fit) ... ok
test_recommend_box_endpoint_success (boxes.tests.RecommendBoxAPITests.test_recommend_box_endpoint_success) ... ok
test_recommend_box_for_order_endpoint (boxes.tests.RecommendBoxAPITests.test_recommend_box_for_order_endpoint) ... ok
test_empty_order_returns_failure (boxes.tests.RecommendBoxServiceTests.test_empty_order_returns_failure) ... ok
test_multiple_items_total_volume_considered (boxes.tests.RecommendBoxServiceTests.test_multiple_items_total_volume_considered) ... ok
test_no_box_fits_returns_failure_with_reasons (boxes.tests.RecommendBoxServiceTests.test_no_box_fits_returns_failure_with_reasons) ... ok
test_no_boxes_configured_returns_failure (boxes.tests.RecommendBoxServiceTests.test_no_boxes_configured_returns_failure) ... ok
test_picks_cheapest_box_that_fits (boxes.tests.RecommendBoxServiceTests.test_picks_cheapest_box_that_fits) ... ok
test_recommend_box_for_persisted_order (boxes.tests.RecommendBoxServiceTests.test_recommend_box_for_persisted_order) ... ok
test_skips_boxes_that_are_individually_too_small (boxes.tests.RecommendBoxServiceTests.test_skips_boxes_that_are_individually_too_small) ... ok
test_weight_capacity_enforced_even_if_dimensions_fit (boxes.tests.RecommendBoxServiceTests.test_weight_capacity_enforced_even_if_dimensions_fit) ... ok

----------------------------------------------------------------------
Ran 17 tests in 0.163s

OK
Destroying test database for alias 'default' ('file:memorydb_default?mode=memory&cache=shared')...
```

Or link your CI run here:

- GitHub Actions run: (paste link)
