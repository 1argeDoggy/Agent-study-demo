from agent.react_agent import ReactAgent

if __name__ == "__main__":
    agent = ReactAgent()
    answer = agent.run("中国新能源汽车补贴政策这几年发生了哪些变化？对消费者和车企分别有什么影响？", max_iterations=3, verbose=True)
    print("\n=== 最终答案 ===")
    print(answer)
