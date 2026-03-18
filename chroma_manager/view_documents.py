from chroma_manager.chroma_db import ChromaDBManager


def view_all_documents():
    """查看所有数据库中的文档"""
    # 初始化数据库管理器
    db_manager = ChromaDBManager()
    
    # 获取所有集合
    collections = db_manager.list_collections()
    
    if not collections:
        print("数据库中没有集合")
        return
    
    print(f"找到 {len(collections)} 个集合：")
    print("=" * 80)
    
    # 遍历每个集合
    for collection in collections:
        collection_name = collection.name
        print(f"\n集合: {collection_name}")
        print("-" * 80)
        
        # 获取集合中的所有文档
        documents = db_manager.get_all_documents(collection_name)
        
        if not documents.get('ids'):
            print("  该集合中没有文档")
            continue
        
        # 显示文档信息
        print(f"  共 {len(documents['ids'])} 个文档：")
        print("  " + "-" * 78)
        
        for i, (doc_id, doc, metadata) in enumerate(zip(
            documents['ids'], 
            documents['documents'], 
            documents.get('metadatas', [{}] * len(documents['ids']))
        )):
            print(f"  文档 {i+1} (ID: {doc_id})")
            print(f"  内容: {doc[:100]}..." if len(doc) > 100 else f"  内容: {doc}")
            if metadata:
                print(f"  元数据: {metadata}")
            print("  " + "-" * 78)
    
    print("=" * 80)


if __name__ == "__main__":
    view_all_documents()
