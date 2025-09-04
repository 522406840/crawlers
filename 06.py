'''
Author: fengzhi.pang
Date: 2025-09-03 08:53:01
LastEditors: fengzhi.pang
LastEditTime: 2025-09-03 17:00:03
FilePath: /practice_01/06.py
Description: 
'''
from selenium import webdriver
from selenium.webdriver import ChromeOptions,Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait 
from selenium.webdriver.support import expected_conditions as EC
import logging
import os
import time
import random
import pandas as pd
from typing import Optional, Tuple, NoReturn

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class JournalCollection(object):
    def __init__(self, hub_url):
        self.doi_list = None
        self.doi_len = 0
        self.citation_number = 0
        self.numeric_value = 0
        self._driver = self._init_driver(hub_url)
        try:
            self._login()
        except Exception as e:
            logging.error("Login failed, please try again")
            if self._driver:
                self._driver.quit()
            raise Exception("Login failed, please try again1")
        
    @property   
    def time_wait(self) -> float:
        return random.uniform(0.15, 0.5)

    def _init_driver(self, hub_url):
        options = ChromeOptions()
        options.add_argument('--incognito')
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        # driver = webdriver.Remote(command_executor=hub_url, options=options)
        driver = webdriver.Chrome(options=options)
        return driver
    
    def _login(self):
        logging.info('log in to the website')
        username, password = os.getenv("USERNAME"), os.getenv("PASSWORD")
        if not username or not password:
            logging.error("username or password is empty")
            if self._driver:
                self._driver.quit()
            raise ValueError("username or password is empty")
        try:
            self._driver.get('https://access.clarivate.com/login?app=wos')
            time.sleep(self.time_wait * 5)
            email_input = WebDriverWait(self._driver, 20, 0.5).until(
                EC.presence_of_element_located((By.XPATH, '//*[@id="mat-input-0"]'))
            )
            time.sleep(self.time_wait * 2)
            email_input.send_keys(username)
            time.sleep(self.time_wait * 4)
            password_input = self._driver.find_element(By.XPATH, '//*[@id="mat-input-1"]')
            time.sleep(self.time_wait * 2)
            password_input.send_keys(password, Keys.ENTER)
            time.sleep(self.time_wait * 4)
            # link = WebDriverWait(self._driver, 10, 0.5).until(
            #     EC.presence_of_element_located((By.XPATH, '//td[contains(@class, "NEWwokErrorContainer")]//a'))
            # )
            # time.sleep(self.time_wait * 9)
            # continue_url = link.get_attribute("href")
            # self._driver.get(continue_url)
            time.sleep(10)
            # accept cookies
            self._accept_cookies()
            self._confirm_continue()
        except Exception:
            raise Exception("Login failed, please try again")
        
    def _accept_cookies(self):
        try:
            accept_button = WebDriverWait(self._driver, 30, 0.5).until(
                EC.presence_of_element_located((By.XPATH, '//*[@id="onetrust-accept-btn-handler"]'))
            )
            if accept_button:
                accept_button.click()
                time.sleep(self.time_wait * 2)
        except Exception:
            pass

    def _confirm_continue(self):
        try:
            checkbox_01 = WebDriverWait(self._driver, 30, 0.5).until(
                EC.presence_of_element_located((By.ID, 'mat-mdc-checkbox-1-input'))
            )
            if checkbox_01:
                checkbox_01.click()
                time.sleep(self.time_wait * 2)
            checkbox_02 = WebDriverWait(self._driver, 30, 0.5).until(
                EC.presence_of_element_located((By.ID, 'mat-mdc-checkbox-2-input'))
            )
            if checkbox_02:
                checkbox_02.click()
                time.sleep(self.time_wait * 2)
            conform_button = WebDriverWait(self._driver, 30, 0.5).until(
                EC.presence_of_element_located((By.ID, 'cbdt_confirm'))
            )
            if conform_button:
                conform_button.click()
                time.sleep(self.time_wait * 5)
        except Exception:
            pass
    
    def run(self, 
            doi_abbreviation: str, 
            repetition_doi:bool, 
            cited_years: str='2023-2024', 
            start_date: str="2025-01-01",
            end_date: str="2025-12-31",
            index: Optional[int]=None
        ) -> Tuple[bool, str, int]:
        self.doi_list = None
        self.doi_len = 0
        self.citation_number = 0
        self.numeric_value = 0
        try:
            return self._run(doi_abbreviation, repetition_doi, cited_years, start_date, end_date, index)
        except Exception as e:
            # After the hub is disconnected, reconnect it
            if ("Max retries exceeded" in str(e)) or ("ConnectionResetError" in str(e)):
                # Reconnect the hub
                logging.info("the hub is disconnected, Reconnecting ... ")
                pass
            raise Exception(e)
        
    def _run(self, 
        doi_abbreviation: str, 
        repetition_doi:bool, 
        cited_years: str='2023-2024', 
        start_date: str="2025-01-01",
        end_date: str="2025-12-31",
        index: Optional[int]=None
    ) -> Tuple[bool, str, int]:
        if repetition_doi:  # ?
            self.doi_list = [f"10.3390/{doi_abbreviation}???????", f"DOI?10.3390/{doi_abbreviation}???????"]
            logging.info(f"There are duplicate DOIs, Use ? Match, doi_abbreviation: {','.join(self.doi_list)}")
        else:  # *
            self.doi_list = [f"10.3390/{doi_abbreviation}*", f"DOI?10.3390/{doi_abbreviation}*"]
            logging.info(f"There are no duplicate DOIs, Use * Match, doi_abbreviation: {','.join(self.doi_list)}")
        self.doi_len = len(self.doi_list)
        self._driver.get("https://webofscience.clarivate.cn/wos/woscc/cited-reference-search")
        if not index:
            # Set the filter box
            self._set_filter()
            # Fill the filter box
            self._fill_keys(cited_years, start_date, end_date)
        else:
            # It's not the first loop. You just need to modify the input box to use it
            self._modify_keys_doi()

    def _set_filter(self) -> NoReturn:
        """
        Set filter box

        Returns:
            None
        """
        # wait for the page to load
        # remove row
        logging.info('set filter row/Add date range')

        # Add date range
        add_date_range_button = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "button[data-ta='add-timespan-row']"))
        )
        if add_date_range_button:
            add_date_range_button.click()
            time.sleep(self.time_wait)

        remove_row_button = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button[aria-label^='Remove search row 2, Cited Work, ']"))
        )
        if remove_row_button:
            remove_row_button.click()
            time.sleep(self.time_wait)

        if self.doi_len >= 2:
            for _ in range(self.doi_len - 1):
                add_row_button = WebDriverWait(self._driver, 10, 0.5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'button[data-ta="add-row"]'))
                )
                add_row_button.click()
                time.sleep(self.time_wait)

    def _modify_keys_doi(self) -> NoReturn:
        """
        To reuse the window, only the doi needs to be modified

        Returns:

        """
        WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button[data-ta="add-row"]'))
        )
        time.sleep(self.time_wait)

        logging.info('modify Cited DOI item')
        doi_input = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-ta='search-criteria-input']"))
        )
        if doi_input:
            doi_input.clear()
            doi_input.send_keys(self.doi_list[0])
            time.sleep(self.time_wait)

        doi_input2 = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f"input[aria-label='Search box 3']"))
        )
        if doi_input2:
            doi_input2.clear()
            doi_input2.send_keys(self.doi_list[1])
            time.sleep(self.time_wait)

    def _fill_keys(self, years: str, start_date: str, end_date: str) -> NoReturn:
        """
        Fill the filter box

        Args:
            years: Citation year
            start_date: Filter the start date
            end_date: Filter the end date

        Returns:
            None
        """
        # Fill Search in
        logging.info('Check the Search in')
        search_in_button = WebDriverWait(self._driver, 15, 0.5).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button[aria-label*='Select databaseWeb of Science Core Collection']")
            )
        )
        if search_in_button.text != "Web of Science Core Collection":
            search_in_button.click()
            search_in_button_in = WebDriverWait(self._driver, 15, 0.5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div[role='menuitem'][aria-label='Web of Science Core Collection']")
                )
            )
            search_in_button_in.click()
            time.sleep(self.time_wait)

        # Editions
        logging.info('Check the Editions')
        editions_button = self._driver.find_element(
            By.CSS_SELECTOR, "button[aria-label='undefinedselectEditionAll']"
        )
        if editions_button.text != "All":
            editions_button.click()
            editions_button_in = WebDriverWait(self._driver, 15, 0.5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "mat-checkbox input[aria-label='Select All']")
                )
            )
            editions_button_in.click()
            time.sleep(self.time_wait)
            editions_button.click()
            time.sleep(self.time_wait)

        logging.info('select Cited DOI')
        doi_button = self._driver.find_element(
            By.CSS_SELECTOR,
            "button[aria-label*='Select search fieldCited Author']"
        )
        if doi_button and doi_button.text != "Cited DOI":
            doi_button.click()
            doi_button_in = WebDriverWait(self._driver, 15, 0.5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div[role='menuitem'][aria-label='Cited DOI']")
                )
            )
            if doi_button_in:
                doi_button_in.click()
                time.sleep(self.time_wait)

        logging.info('input Cited DOI item')
        doi_input = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-ta='search-criteria-input']"))
        )
        if doi_input:
            doi_input.clear()
            doi_input.send_keys(self.doi_list[0])

        logging.info('select Cited Year(s)')
        years_button = self._driver.find_element(
            By.CSS_SELECTOR, "button[aria-label*='Select search fieldCited Year']"
        )
        if years_button and years_button.text != "Cited Year(s)":
            years_button.click()
            years_button_in = WebDriverWait(self._driver, 15, 0.5).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "div[role='menuitem'][aria-label='Cited Year(s)']")
                )
            )
            if years_button_in:
                years_button_in.click()
                time.sleep(self.time_wait)

        logging.info('input Cited Year(s) item')
        years_input = WebDriverWait(self._driver, 10, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[aria-label='Search box 2']"))
        )
        if years_input:
            years_input.clear()
            years_input.send_keys(years)

        logging.info("select Publication Date")
        pub_date_button = self._driver.find_element(By.CSS_SELECTOR, "button[aria-label='Publication Date']")
        if pub_date_button:
            pub_date_button.click()
            pub_date_button_in = WebDriverWait(self._driver, 15, 0.5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='option'][aria-label='Custom']"))
            )
            pub_date_button_in.click()
            time.sleep(self.time_wait)

        logging.info('input Publication Date item')
        start_button = WebDriverWait(self._driver, 15, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-ta='search-timespan-start-input']"))
        )
        if start_button:
            start_button.clear()
            start_button.send_keys(start_date)
            end_button = self._driver.find_element(
                By.CSS_SELECTOR, "input[data-ta='search-timespan-end-input']"
            )
            if end_button:
                end_button.clear()
                end_button.send_keys(end_date)

        # Add or conditions
        if self.doi_len >= 2:
            try:
                and_list = self._driver.find_elements(
                    By.CSS_SELECTOR, 'button[aria-label*="Select search operator"]')
            except Exception:
                time.sleep(self.time_wait * 3)
                and_list = self._driver.find_elements(
                    By.CSS_SELECTOR, 'button[aria-label*="Select search operator"]')
            and_list_tmp = and_list[1:]
            for bu in and_list_tmp:
                if bu and bu.text != "Or":
                    bu.click()
                    time.sleep(self.time_wait)
                    bu_in = WebDriverWait(self._driver, 10, 0.5).until(
                        EC.presence_of_element_located(
                            (By.CSS_SELECTOR, 'div[role="menuitem"][aria-label="Or"]'))
                    )
                    if bu_in:
                        bu_in.click()
                        time.sleep(self.time_wait)

            try:
                doi_select_ems = self._driver.find_elements(
                    By.CSS_SELECTOR, "button[aria-label*='undefinedSelect search fieldCited Author']"
                )
            except Exception:
                time.sleep(self.time_wait * 3)
                doi_select_ems = self._driver.find_elements(
                    By.CSS_SELECTOR, "button[aria-label*='Select search fieldCited Year']"
                )
            for doi_s in doi_select_ems:
                if doi_s and doi_s.text != "Cited DOI":
                    doi_s.click()
                    time.sleep(self.time_wait)
                    doi_s_in = WebDriverWait(self._driver, 15, 0.5).until(
                        EC.presence_of_element_located(
                            (By.CSS_SELECTOR, "div[role='menuitem'][aria-label='Cited DOI']")
                        )
                    )
                    if doi_s_in:
                        doi_s_in.click()
                        time.sleep(self.time_wait)

            doi_list_tmp: list = self.doi_list[1:]
            for k, doi in enumerate(doi_list_tmp):
                doi_input = WebDriverWait(self._driver, 10, 0.5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, f"input[aria-label='Search box {3 + k}']"))
                )
                if doi_input:
                    doi_input.clear()
                    doi_input.send_keys(doi)

    def _input_button(self, button: str) -> NoReturn:
        """
        select button

        Args:
            button: select button name
            0/1000

        Returns:
            None
        """
        logging.info(f'Click the "Filter Quantity" button, Filter {button}')
        input_button = WebDriverWait(self._driver, 15, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button.mat-mdc-menu-trigger.option-button.mat-primary'))
        )
        if input_button:
            input_button.click()
            if button == '0':
                button_0 = WebDriverWait(self._driver, 5, 0.5).until(
                    EC.presence_of_element_located((
                        By.XPATH, '//button[@mat-menu-item]//span[normalize-space()="0"]/..'))
                )
                button_0.click()
                time.sleep(self.time_wait * 4)
            else:
                button_1000 = WebDriverWait(self._driver, 5, 0.5).until(
                    EC.presence_of_element_located((By.XPATH, '//button[normalize-space()="1,000"]'))
                )
                button_1000.click()
                time.sleep(self.time_wait * 4)

    def _see_result(self) -> Tuple[bool, int, str]:
        """
        This method is used to see the result

        Returns:
            bool: True if the search is successful, False otherwise
            int: The number of citations
            str: message
        """
        logging.info('Click the "See Results" button')
        button = WebDriverWait(self._driver, 20, 0.5).until(
            EC.presence_of_element_located((By.ID, "snSeeResults"))
        )
        if button:
            button.click()
            time.sleep(self.time_wait * 3)

        try:
            result = WebDriverWait(self._driver, 20, 0.5).until(
                EC.presence_of_element_located((By.ID, "GenericFD-search-searchInfo-parent"))
            )
            if result:
                count_span = self._driver.find_element(By.CSS_SELECTOR, 'span.brand-blue')
                citation_count = count_span.text.replace(",", "")
                logging.info(f"Citation count: {citation_count}")
                return True, int(citation_count), ""
        except Exception as e:
            return False, 0, str(e)

    def _within_1000(self) -> Tuple[bool, int, str]:
        """
        Checks if the number of citations is within 1000

        Returns:
            bool: True if the search is successful, False otherwise
            int: The number of citations
            str: message
        """
        self._input_button('1000')
        return self._see_result()

    @staticmethod
    def _page_start_end(target_range_start: int, target_range_end: int, total_items_per_page: int = 50
                        ) -> Tuple[int, int]:
        """
        Obtain the starting page and the last page within the current 1000

        Args:
            target_range_start:
            target_range_end:

        Returns:
            start_page:
            end_page:
        """
        start_page = (target_range_start - 1) // total_items_per_page + 1
        end_page = (target_range_end - 1) // total_items_per_page + 1
        return start_page, end_page

    def _select_all_50(self) -> NoReturn:
        """
        Select 50 pieces of data on a single page

        Returns:
            None
        """
        input_select = WebDriverWait(self._driver, 20, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[aria-label="Select"]'))
        )
        if input_select:
            input_select.click()
            time.sleep(self.time_wait)

    def _back_to_list(self):
        """
        Back to the list

        Returns:

        """
        back = WebDriverWait(self._driver, 15, 0.5).until(
            EC.presence_of_element_located((
                By.XPATH,
                '//button[.//span[contains(@class, "mdc-button__label") and contains(text(), "Back to list")]]'))
        )
        if back:
            back.click()
            time.sleep(self.time_wait * 2)

    def _get_all(self, numeric_value: int) -> Tuple[bool, int, str]:
        """
        Gets all the citation numbers

        Args:
            numeric_value: The number of citations

        Returns:
            bool: True if the search is successful, False otherwise
            int: The number of citations
            str: message
        """
        num_res = 0

        logging.info('Get the first 1000 first')
        is_ok, num1, msg = self._within_1000()
        if not is_ok:
            return False, 0, msg
        num_res += num1
        time.sleep(self.time_wait * 3)

        logging.info('Turn the page for further information')
        multiple_1000 = numeric_value / 1000
        if int(multiple_1000) == multiple_1000:
            multiple_1000 = int(multiple_1000)
        else:
            multiple_1000 = int(multiple_1000) + 1

        for multiple_1000_item in range(1, multiple_1000):
            self._back_to_list()
            # select 0
            self._input_button("0")

            start = multiple_1000_item * 1000 + 1
            end = (multiple_1000_item + 1) * 1000
            if end >= numeric_value:
                end = numeric_value
            start_page, end_page = self._page_start_end(start, end, 50)
            while start_page <= end_page:
                logging.info(f'get the Results, page: {start_page} - {end_page}')

                # page turning
                input_page = WebDriverWait(self._driver, 20, 0.5).until(
                    EC.presence_of_element_located((By.ID, "snNextPageTop"))
                )
                if input_page:
                    input_page.clear()
                    input_page.send_keys(start_page, Keys.ENTER)
                    self._wait_page_load()
                    self._select_all_50()
                start_page += 1
            is_ok2, num2, msg2 = self._see_result()
            if not is_ok2:
                return False, 0, msg2
            num_res += num2
        return True, num_res, ""

    def _get_citation_number(self, numeric_value: int) -> Tuple[bool, int, str]:
        """
        Get citation

        Args:
            numeric_value: The number of citations

        Returns:
            bool: True if the search is successful, False otherwise
            int: The number of citations
            str: message
        """
        if numeric_value <= 1000:
            logging.info('The number of citations is within 1000, The result can be obtained directly')
            return self._within_1000()
        else:
            logging.info('The number of citations is not within 1000, It is necessary to turn pages to obtain the data')
            return self._get_all(numeric_value)

    def _wait_page_load(self) -> NoReturn:
        """
        Wait for the page to load

        Returns:
            None
        """
        logging.info('Wait for the literature to load')
        WebDriverWait(self._driver, 15, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.mdc-checkbox__native-control"))
        )
        time.sleep(self.time_wait * 6)

    def _search(self) -> Tuple[bool, int, str]:
        """
        Search for the journals citation data

        Returns:
            bool: True if the search is successful, False otherwise
            int: The number of citations
            str: message
        """
        logging.info('Start searching for relevant literature')
        time.sleep(self.time_wait)
        search_button = self._driver.find_element(By.CSS_SELECTOR, "button[data-ta='run-search']")
        if search_button:
            search_button.click()

        try:
            self._wait_page_load()
        except Exception:
            msg = "No results found for the DOI: {}".format(', '.join(self.doi_list))
            logging.info(msg)
            return True, 0, msg

        # Determine the total number
        h1_element = WebDriverWait(self._driver, 5, 0.5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h1.cited-hits"))
        )
        try:
            cited_number = h1_element.find_element(By.TAG_NAME, "strong").text
            numeric_value = int(cited_number.replace(",", ""))
            self.numeric_value = numeric_value
            logging.info(f"journals cited number is {numeric_value}")
            return self._get_citation_number(numeric_value)
        except Exception as e:
            logging.error(f"journals cited number is 0, please check the website")
            return False, 0, str(e)


if __name__ == '__main__':
        jc = JournalCollection('http://127.0.0.1:17000/wd/hub')
        data = [
            [65, "Journal of Personalized Medicine", "JPM", "jpm", "jpm"],
            [172, "Medicines", "Medicines", "medicines", "medicines"],
            [103, "Challenges", "Challenges", "challenges", "challe"],
        ]
        len_data = len(data)
        df = pd.DataFrame(data, columns=["id", "name_full", "name_short", "name_system", "doi_abbreviation"])
        print(df)
        for index, doi in enumerate(data):
            logging.info(f"-----> total: {len_data}, current index: {index}, current doi: {doi}")
            try:
                # Check if there are any other matches doi_abbreviation
                is_ok, result, msg = jc.run(doi[4], False, index=index)
                logging.info(f"-----> successfully, id: {doi[0]}, doi: {doi[4]}, citation count: {result}, msg: {msg}")
            except Exception as e:
                is_ok, result, msg = False, 0, str(e)
                logging.error(f"-----> failed, msg: {msg}")

            new_row = pd.DataFrame([{'id': doi[0], 'name_full': doi[1], 'name_short': doi[2], 'name_system': doi[3],
                                     'doi_abbreviation': doi[4], 'doi_model': ','.join(jc.doi_list),
                                     'numeric_value': str(jc.numeric_value),
                                     'count': str(result) if is_ok else msg}])
            df = pd.concat([df, new_row], ignore_index=True)
        if len(df):
            df.to_csv("result.csv", index=False)