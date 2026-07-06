<template>
  <el-card class="club-card" shadow="hover" @click="$router.push(`/club/${club.club_id}`)">
    <div class="card-content">
      <h3>{{ (club?.club_name?.trim() && club?.club_name) || '未命名社团' }}</h3>
      <p class="type"><strong>分类：</strong>{{ (club?.type?.trim() && club?.type) || '-' }}</p>
      <p class="president"><strong>社长：</strong>{{ (club?.president_name?.trim() && club?.president_name) || '-' }}</p>
      <p class="count"><strong>成员：</strong>{{ club?.member_count || 0 }}</p>
      <p class="intro">{{ (club?.introduction?.trim() && club?.introduction) ? club.introduction.slice(0, 40) + '...' : '暂无简介' }}</p>
    </div>
    <div class="actions" @click.stop>
      <el-button
        v-if="userRole === 0 && !isJoined"
        size="small"
        type="primary"
        @click="$emit('join', club.club_id)"
      >申请加入</el-button>
      <el-tag v-else-if="userRole === 0 && isJoined" type="success">已加入</el-tag>
      <el-button
        v-if="userRole === 1 && club?.president === userId"
        size="small"
        type="warning"
        @click="$router.push(`/president/manage/${club.club_id}`)"
      >管理后台</el-button>
    </div>
  </el-card>
</template>

<script>
export default {
  name: 'ClubCard',
  props: {
    club: Object,
    userRole: Number,
    userId: Number,
    isJoined: Boolean
  },
  emits: ['join']
}
</script>

<style scoped>
.club-card {
  width: 280px;
  cursor: pointer;
  transition: transform 0.2s;
}
.club-card:hover {
  transform: translateY(-5px);
}
.card-content {
  min-height: 150px;
}
h3 {
  margin: 0 0 10px;
  font-size: 18px;
}
.type, .president, .count, .intro {
  margin: 6px 0;
  font-size: 14px;
  color: #555;
}
.actions {
  text-align: center;
  margin-top: 15px;
}
</style>