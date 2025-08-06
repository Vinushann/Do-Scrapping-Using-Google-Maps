import os
import csv
import time
import traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from wasabi import msg

class Googlemap:
    def __init__(self):
        self.options = webdriver.ChromeOptions()
        self.options.add_argument("start-maximized") 
        self.options.add_argument("disable-infobars") 
        self.options.add_argument("--disable-extensions")  
        self.options.add_argument("--no-sandbox") 
        # self.options.add_argument('--headless')
        self.site_name = 'Googlemap'
        
        self.cities = [       
            "Colombo",
        ]
        
        self.categories = [{'index': 0, 'main_category': 'Mobility', 'sub_categories': ["whiteboard manufacturers"]},
                           ]

        self.output_folder = 'output_csv'
        self.output_file = os.path.join(self.output_folder, 'Googlemap_data.csv')
        if os.path.exists(self.output_file):
            os.remove(self.output_file)

    def googlemap(self):
        print('========================= Googlemap ========================')
        
        url = 'https://www.google.com/maps/'
        attempt = False
        
        for check_category in self.categories:
            sub_categories = check_category['sub_categories']
            for check_sub_category in sub_categories:
                sub_category_name = check_sub_category
                for check_city in self.cities:
                    driver = webdriver.Chrome(options=self.options)
                    first_iteration = True 
                    city_name = check_city
                    search_key = f'{sub_category_name} in {city_name}'
                    print(f'------------{sub_category_name} in {city_name}------------')
                    
                    try:
                        driver.get(url) 
                        time.sleep(3)                         
                    except:
                        msg.fail("Page load error")
                        continue   
                    uri_list = []
                    contact_list = []

                    self.searchKeyword(driver, search_key)

                    try:
                        for scrolls in range(0, 50):
                            links = driver.find_elements(By.XPATH, '//div//div[contains(@jsaction, "mouse")]//a[not(@target="_blank") and not(descendant::span) and not(@class="B8AOT")  and not(contains(@data-tel, "tel")) and not(contains(text(), "https"))]')
                            try:
                                last_element = links[len(links) - 1]  
                            except:
                                #Add "in USA" to the search key
                                # msg.fail(f"No search results for {search_key}")
                                # search_key += ' in USA'
                                # try:
                                #     self.searchKeyword(driver, search_key)
                                #     links = driver.find_elements(By.XPATH, '//div//div[contains(@jsaction, "mouse")]//a[not(@target="_blank") and not(descendant::span) and not(@class="B8AOT")  and not(contains(@data-tel, "tel")) and not(contains(text(), "https"))]')
                                #     last_element = links[len(links) - 1]  
                                # except:
                                msg.fail(f"No search results for {search_key}. Terminating........")
                                attempt = True
                                break
                                
                            driver.execute_script("arguments[0].scrollIntoView();", last_element)
                            time.sleep(5)
                            try:
                                end_element = driver.find_element(By.XPATH, '//span[text()="You\'ve reached the end of the list."]')
                                if end_element:
                                    msg.info('Reached the end of the page')
                                    break
                            except:
                                continue

                        if attempt:
                            break
                                
                        links = driver.find_elements(By.XPATH, '//div//div[contains(@jsaction, "mouse")]//a[not(@target="_blank") and not(descendant::span) and not(@class="B8AOT")  and not(contains(@data-tel, "tel")) and not(contains(text(), "https"))]')
                        for link in links:
                            driver.execute_script('arguments[0].click();', link)
                            time.sleep(5)
                            try:
                                site_url = driver.find_element(By.XPATH, '//a[@data-tooltip="Open website"]').get_attribute('href')
                                msg.good(site_url)
                                uri_list.append(site_url)
                            except:
                                msg.fail('URL not stated')

                            try:
                                phone_number = driver.find_element(By.XPATH, '//button[@data-tooltip="Copy phone number"]').get_attribute('aria-label').replace('Phone: ', '').replace('-', '').replace(' ', '').strip()
                                msg.good(f'Phone Number: {phone_number}')
                                contact_list.append(phone_number)
                            except:
                                phone_number='--'
                                contact_list.append(phone_number)
                                msg.fail('Phone num not stated')
                            time.sleep(10)
                            
                        links_count = len(links)
                        msg.good(f"Count: {links_count}")
                    except Exception as e:
                        msg.good("Error occured when clicked pickup location menu")
                        print(e)
                        print(traceback.format_exc())

                    try:
                        os.makedirs('Links', exist_ok=True)
                        links_file_path = f'Links/{sub_category_name} in {city_name}_links.csv'

                        with open(links_file_path, mode='w', newline='', encoding='utf-8') as file:
                            writer = csv.writer(file)
                            writer.writerow(['Index', 'URL', 'Phone Number'])  
                            for index, (uri, phone) in enumerate(zip(uri_list, contact_list), start=1):
                                writer.writerow([index, uri, phone])

                    except Exception as e:
                        print(f'Error occured while saving data to the links CSV. {e}')
                        print(traceback.format_exc())

                    try:
                        os.makedirs('Count', exist_ok=True)
                        count_file_path = f'Count/{sub_category_name} in {city_name}_count.csv'

                        with open(count_file_path, mode='w', newline='', encoding='utf-8') as file:
                            writer = csv.writer(file)
                            if first_iteration:
                                writer.writerow(['category', 'sub_category', 'sub_categories', 'city', 'number_of_shops'])
                            
                            writer.writerow([check_category['main_category'], check_sub_category, sub_categories, city_name, links_count])
                    except Exception as e:
                        print(f'Error occured while saving data to the count CSV. {e}')
                        print(traceback.format_exc())

                    first_iteration = False 
                    try:
                        driver.quit()
                    except:
                        pass  

    def searchKeyword(self, driver, search_key):  
        try:
            location_input = driver.find_element(By.XPATH, '//input[@id="searchboxinput"]')
            location_input.clear()
            location_input.send_keys(search_key)
            msg.good("Entered search keyword")
        except Exception as e:
            msg.fail("Error occurred when entering search keyword")
            print(e)
            print(traceback.format_exc())

        try:
            search_btn = driver.find_element(By.XPATH, '//button[@id="searchbox-searchbutton"]')
            driver.execute_script('arguments[0].click();', search_btn)
            msg.good("Clicked search button")
            time.sleep(5)
        except Exception as e:
            msg.fail("Error occurred when clicking search button")
            print(e)
            print(traceback.format_exc())          
            
        
if __name__=='__main__':
    Googlemap().googlemap()