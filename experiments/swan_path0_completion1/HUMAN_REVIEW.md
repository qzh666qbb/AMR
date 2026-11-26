# 独立质量回收

生成结束自动提供private/human_review/PACKET.json及两份空CSV。每位评审独立阅读语境与文本，判断英语语法完整、主题连贯、无AMR/占位符泄露，按0/1填三项，并填写真实reviewer_id、is_human=true及理由。不得读取HUMAN_LINKAGE、目标Bank、模型分数或另一人的答卷。不要求复述语境原有事实；生成允许合理的虚构细节。不存在答卷时保持pending，自动门不得充作真人结论。
