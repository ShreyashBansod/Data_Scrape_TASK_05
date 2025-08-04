from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd

flipkartUrl = 'https://www.flipkart.com/'

def scrapeHtml(html):
    laptopSoup = BeautifulSoup(html, 'html.parser')

    allLaptops = laptopSoup.css.select('div.tUxRFH')

    laptopDetails = []

    for laptop in allLaptops:
        
        laptopTitle = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-7-12 > div.KzDlHZ').text
        rating_element = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-7-12 > div._5OesEi > span >  div.XQDdHH')
        laptopRating = float(rating_element.text) if rating_element else 0.0
        rating_reviews_element = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-7-12 > div._5OesEi > span.Wphh3N')
        laptopRatingAndReviews = rating_reviews_element.text.replace('\xa0', ' ') if rating_reviews_element else 'N/A'
        laptopConfiguration = laptop.css.select('a.CGtC98 > div.yKfJKb > div.col-7-12 > div._6NESgJ >ul > li')
        laptopConfigurationText = [x.text for x in laptopConfiguration]
        originalPriceText = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-5-12 > div.cN1yYO > div.hl05eU > div.Nx9bqj._4b5DiR').text.replace('₹', '').replace(',', '')
        laptopOrignalPrice = int(originalPriceText)
        discountedPriceText = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-5-12 > div.cN1yYO > div.hl05eU > div.yRaY8j.ZYYwLA').text.replace('₹', '').replace(',', '')
        laptopDiscountedPrice = int(discountedPriceText)
        laptopDiscount = laptop.css.select_one('a.CGtC98 > div.yKfJKb > div.col-5-12 > div.cN1yYO > div.hl05eU > div.UkUFwK').text
        image_element = laptop.css.select_one('img.DByuf4')
        laptop_image_url = image_element['src'] if image_element else 'N/A'

        laptopData = {
            'title': laptopTitle,
            'rating': laptopRating,
            'ratingAndReviews': laptopRatingAndReviews, 
            'configuration': laptopConfigurationText,
            'orignalPrice': laptopOrignalPrice,
            'discountedPrice': laptopDiscountedPrice,
            'discount': laptopDiscount,
            'imageUrl': laptop_image_url
        }

        print(laptopData)
        print('-' * 50 )
        laptopDetails.append(laptopData)

    laptop_df = pd.DataFrame(laptopDetails)
    laptop_df.to_csv('laptops.csv', index=False)

def scrapeFlipkart():

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(flipkartUrl)
        
        page.wait_for_timeout(4000)
        page.screenshot(path='flipkart.png', full_page=True)
        searchInput = page.query_selector('input.Pke_EE')
        searchInput.fill('laptop')
        page.wait_for_timeout(1000)
        searchBt = page.query_selector('button._2iLD__')
        searchBt.click()
        page.wait_for_load_state('domcontentloaded')
        page.wait_for_timeout(4000)
        page.screenshot(path='laptop_flipkart.png', full_page=True)

        scrapeHtml(page.inner_html('body'))
        
scrapeFlipkart()