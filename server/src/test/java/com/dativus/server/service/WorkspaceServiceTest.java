package com.dativus.server.service;

import com.dativus.server.entity.User;
import com.dativus.server.entity.Workspace;
import com.dativus.server.entity.WorkspaceMember;
import com.dativus.server.repository.ChatSessionRepository;
import com.dativus.server.repository.UserRepository;
import com.dativus.server.repository.WorkspaceRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.util.ReflectionTestUtils;

import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.BDDMockito.given;

@ExtendWith(MockitoExtension.class)
@DisplayName("WorkspaceService.isMember — 워크스페이스 전환·WebSocket 권한 검사")
class WorkspaceServiceTest {

    @Mock WorkspaceRepository workspaceRepository;
    @Mock UserRepository userRepository;
    @Mock ChatSessionRepository chatSessionRepository;

    @InjectMocks WorkspaceService workspaceService;

    private static final UUID USER_ID  = UUID.fromString("00000000-0000-0000-0000-00000000000a");
    private static final UUID MY_WS    = UUID.fromString("00000000-0000-0000-0000-00000000000b");
    private static final UUID OTHER_WS = UUID.fromString("00000000-0000-0000-0000-00000000000c");

    private User user;

    @BeforeEach
    void setUp() {
        user = new User("tester", "tester@example.com", "hash");
        ReflectionTestUtils.setField(user, "id", USER_ID);
        Workspace ws = new Workspace("내 팀", "ABC123");
        ReflectionTestUtils.setField(ws, "id", MY_WS);
        user.getWorkspaceMembers().add(new WorkspaceMember(user, ws, "MEMBER"));
    }

    @Test
    @DisplayName("소속된 워크스페이스면 true")
    void member_returnsTrue() {
        given(userRepository.findById(USER_ID)).willReturn(Optional.of(user));
        assertThat(workspaceService.isMember(USER_ID, MY_WS)).isTrue();
    }

    @Test
    @DisplayName("소속되지 않은 워크스페이스면 false")
    void nonMember_returnsFalse() {
        given(userRepository.findById(USER_ID)).willReturn(Optional.of(user));
        assertThat(workspaceService.isMember(USER_ID, OTHER_WS)).isFalse();
    }

    @Test
    @DisplayName("없는 유저면 false")
    void unknownUser_returnsFalse() {
        given(userRepository.findById(USER_ID)).willReturn(Optional.empty());
        assertThat(workspaceService.isMember(USER_ID, MY_WS)).isFalse();
    }
}
