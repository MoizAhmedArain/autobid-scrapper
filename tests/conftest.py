"""Shared pytest fixtures for scraper tests."""

import pytest

SAMPLE_PAGE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head><title>Car Prices in Pakistan 2026</title></head>
<body>
  <h2 id="new-cars">New Car Prices in Pakistan 2026</h2>
  <p>Latest new car prices:</p>
  <div class="overflow-x-auto">
    <table>
      <caption class="sr-only">New Car Prices in Pakistan 2026</caption>
      <thead>
        <tr>
          <th scope="col">Brand</th>
          <th scope="col">Model</th>
          <th scope="col">Engine</th>
          <th scope="col">Transmission</th>
          <th scope="col">Price</th>
          <th scope="col">Segment</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td> Toyota </td>
          <td> Yaris </td>
          <td> 1.5L </td>
          <td> CVT </td>
          <td> Rs. 4,900,000 </td>
          <td> Entry Sedan </td>
        </tr>
        <tr>
          <td>Honda</td>
          <td>Civic</td>
          <td>1.5L Turbo</td>
          <td>CVT</td>
          <td>Rs. 7,200,000</td>
          <td>Sedan</td>
        </tr>
        <tr>
          <td>Suzuki</td>
          <td>Alto</td>
          <td>0.7L</td>
          <td>5-Speed Manual</td>
          <td>Rs. 4,500,000</td>
          <td>Hatchback</td>
        </tr>
      </tbody>
    </table>
  </div>

  <h2 id="used-cars">Used Car Prices Guide in Pakistan</h2>
  <div>
    <table>
      <caption class="sr-only">Used Car Prices in Pakistan</caption>
      <thead>
        <tr>
          <th>Make</th>
          <th>Model &amp; Year</th>
          <th>Price Range</th>
          <th>Condition</th>
          <th>vs New Savings</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Toyota</td>
          <td>Corolla 2023</td>
          <td>Rs. 5,500,000 - 6,200,000</td>
          <td>Excellent</td>
          <td>15-20%</td>
        </tr>
      </tbody>
    </table>
  </div>
</body>
</html>
"""


@pytest.fixture
def sample_html() -> str:
    """Return realistic mock HTML containing both new and used car tables."""
    return SAMPLE_PAGE_HTML
