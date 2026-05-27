import json
import os

class Book:
    def __init__(self, title: str, isbn: str, status: str = "available"):
        self.title = title
        self.isbn = isbn
        self.status = status

    def to_dict(self):
        return {"title": self.title, "isbn": self.isbn, "status": self.status}


class LibrarySystem:
    def __init__(self, db_file: str = "lib_data.json"):
        self.db_file = db_file
        self.books = {}  # 使用字典以 ISBN 作為 Key，優化搜尋查詢速度 (O(1))
        self.load_data()

    def load_data(self):
        """讀取 JSON 檔案，加入強健的異常處理"""
        if not os.path.exists(self.db_file):
            return
        
        try:
            with open(self.db_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 將 JSON 陣列還原為記憶體中的 Book 物件字典
                for item in data:
                    self.books[item["isbn"]] = Book(item["title"], item["isbn"], item["status"])
        except (json.JSONDecodeError, KeyError, PermissionError) as e:
            print(f"[系統警告] 檔案讀取或解析失敗 ({e})，將初始化空資料庫。")
            self.books = {}

    def save_data(self):
        """系統退出時，一次性將記憶體資料寫入磁碟（高效率優化）"""
        try:
            with open(self.db_file, "w", encoding="utf-8") as f:
                # 將所有 Book 物件轉回 dict 陣列後存入 JSON
                json_data = [book.to_dict() for book in self.books.values()]
                json.dump(json_data, f, ensure_ascii=False, indent=4)
            print("💾 資料已成功安全存檔。")
        except IOError as e:
            print(f"[錯誤] 無法寫入檔案: {e}")

    def add_book(self, raw_input: str):
        """新增書籍，支援限制切割次數以防書名內含斜線"""
        # 使用 split("/", 2) 限制最大切割次數，解決邊緣狀況 Bug
        parts = [p.strip() for p in raw_input.split("/", 2)]
        
        if len(parts) != 3:
            print("Format Error (正確格式: add 書名/ISBN/狀態)")
            return

        title, isbn, status = parts

        if isbn in self.books:
            print("ISBN Exist")
        else:
            self.books[isbn] = Book(title, isbn, status)
            print("Success")

    def show_books(self):
        """展示所有圖書"""
        if not self.books:
            print("目前圖書館內無任何藏書。")
            return
        for isbn, book in self.books.items():
            print(f"書名: {book.title}, ISBN: {book.isbn}, 狀態: {book.status}")

    def borrow_book(self, isbn: str):
        """借書功能，加入健全的狀態檢查防呆機制"""
        isbn = isbn.strip()
        if isbn not in self.books:
            print("Book Not Found")
            return
        
        book = self.books[isbn]
        if book.status == "borrowed":
            print("Book Already Borrowed")
        else:
            book.status = "borrowed"
            print("Updated")


def main():
    library = LibrarySystem()
    print("=== 現代化圖書管理系統 v1.0 (Modern JSON) ===")
    
    while True:
        try:
            op = input("> ").strip()
            if not op:
                continue

            if op == "exit":
                library.save_data()
                print("系統關閉")
                break
            elif op.startswith("add "):
                library.add_book(op[4:])
            elif op == "show":
                library.show_books()
            elif op.startswith("borrow "):
                library.borrow_book(op[7:])
            else:
                print("Unknown Command")
                
        except KeyboardInterrupt:
            # 捕捉使用者在終端機按下 Ctrl+C 的例外，強迫安全存檔
            print("\n[偵測到強行中斷] 正在啟動緊急安全存檔...")
            library.save_data()
            print("系統安全關閉")
            break

if __name__ == "__main__":
    main()